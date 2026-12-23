"""Run: python3 -m unittest discover hooks"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).with_name("require-model.py")
ROOT = HOOK.resolve().parent.parent


def run(tool_input, tool="Agent", agents=None, config_dir=None, subdir=""):
    with tempfile.TemporaryDirectory() as home:
        for name, model in (agents or {}).items():
            path = Path(home, config_dir or ".claude", "agents", f"{name}.md")
            path.parent.mkdir(parents=True, exist_ok=True)
            line = f"model: {model}\n" if model else ""
            path.write_text(f"---\nname: {path.stem}\n{line}---\nbody\n")
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CONFIG_DIR"}
        env.update(HOME=home, CLAUDE_PLUGIN_ROOT=str(ROOT))
        if config_dir is not None:
            env["CLAUDE_CONFIG_DIR"] = str(Path(home, config_dir)) if config_dir else ""
        payload = json.dumps({"tool_name": tool, "tool_input": tool_input, "cwd": str(Path(home, subdir))})
        p = subprocess.run([sys.executable, HOOK], input=payload, env=env,
                           capture_output=True, text=True)
        return p.returncode, p.stdout


def filled(result):
    code, out = result
    assert code == 0, code
    return json.loads(out)["hookSpecificOutput"]["updatedInput"]["model"] if out else None


class RequireModel(unittest.TestCase):
    def test_explicit_model_allowed(self):
        self.assertEqual(run({"subagent_type": "general-purpose", "model": "sonnet"})[0], 0)

    def test_inherit_and_missing_filled_with_sonnet(self):
        self.assertEqual(filled(run({"subagent_type": "general-purpose", "model": "inherit"})), "sonnet")
        self.assertEqual(filled(run({"subagent_type": "general-purpose", "prompt": "list the files"})), "sonnet")

    RISKY = [
        "review the session token check", "fix the payment retry", "write the DB migration",
        "review the OAuth callback", "encrypt the backup", "decrypt the payload", "fix the login form",
        "sign-in redirect loop", "verify the JWT", "RBAC rules for admins", "access control on /admin",
        "Stripe webhook handler", "checkout total is wrong", "pricing page tiers", "ledger reconciliation",
        "wallet balance", "transaction rollback", "PII in logs", "possible SQLi in search", "SSRF in fetcher",
        "CVE-2026-1234 patch", "sanitize user input", "truncate the events table", "drop column email",
        "rm -rf the cache dir", "purchase flow", "we charge the card twice", "chargeback dispute", "rotate the API key", "refresh token expiry",
        "data integrity check", "delete all user rows", "drop the users table", "fix the logins", "fix payouts",
    ]
    SAFE = [
        "list the authors in authors.md", "count tokens in the prompt", "tokens are expensive",
        "in this session we fixed it", "the delete button is misaligned", "summarize the JSON schema docs",
        "who is in charge of releases", "explain dependency injection", "read the production build log",
        "list the files", "find the first error in the log in /var/app",
    ]

    def test_risky_prompt_filled_with_opus(self):
        for prompt in self.RISKY:
            self.assertEqual(filled(run({"subagent_type": "general-purpose", "prompt": prompt})), "opus", prompt)

    def test_ordinary_prompt_filled_with_sonnet(self):
        for prompt in self.SAFE:
            self.assertEqual(filled(run({"subagent_type": "general-purpose", "prompt": prompt})), "sonnet", prompt)

    def test_missing_subagent_type_uses_general_purpose_definition(self):
        self.assertEqual(run({"prompt": "p"}, agents={"general-purpose": "haiku"}), (0, ""))
        self.assertEqual(filled(run({"subagent_type": "general-purpose", "description": "Auth review", "prompt": "x"})), "opus")

    def test_fill_keeps_other_fields(self):
        _, out = run({"subagent_type": "general-purpose", "prompt": "p", "description": "d"})
        self.assertEqual(json.loads(out)["hookSpecificOutput"]["updatedInput"],
                         {"subagent_type": "general-purpose", "prompt": "p", "description": "d", "model": "sonnet"})

    def test_fork_allowed(self):
        self.assertEqual(run({"subagent_type": "fork"})[0], 0)

    def test_every_shipped_agent_pins_a_model_and_passes(self):
        manifest = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        for path in manifest["agents"]:
            st = f"{manifest['name']}:{Path(path).stem}"
            self.assertEqual(run({"subagent_type": st})[0], 0, st)
        self.assertEqual(filled(run({"subagent_type": f"{manifest['name']}:nope"})), "sonnet")

    def test_user_agent_with_model_untouched_without_filled(self):
        self.assertEqual(run({"subagent_type": "general-purpose"}, agents={"general-purpose": "sonnet"}), (0, ""))
        self.assertEqual(filled(run({"subagent_type": "mine"}, agents={"mine": None})), "sonnet")

    def test_user_agent_found_under_claude_config_dir(self):
        agents = {"general-purpose": "sonnet"}
        self.assertEqual(run({"subagent_type": "general-purpose"}, agents=agents, config_dir=".claude-alt"), (0, ""))
        self.assertEqual(run({"subagent_type": "general-purpose"}, agents=agents, config_dir=""), (0, ""))

    def test_builtin_explore_rewritten_unless_user_override(self):
        code, out = run({"subagent_type": "Explore", "prompt": "p"})
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["hookSpecificOutput"]["updatedInput"],
                         {"subagent_type": "Explore", "prompt": "p", "model": "haiku"})
        self.assertEqual(run({"subagent_type": "Explore"}, agents={"Explore": "haiku"}), (0, ""))

    def test_builtin_plan_runs_on_opus(self):
        self.assertEqual(filled(run({"subagent_type": "Plan", "prompt": "p"})), "opus")

    def test_quoted_frontmatter_pin_respected(self):
        self.assertEqual(run({"subagent_type": "q"}, agents={"q": '"opus"'}), (0, ""))
        self.assertEqual(filled(run({"subagent_type": "q"}, agents={"q": '"inherit"'})), "sonnet")

    def test_other_plugins_agents_left_alone(self):
        self.assertEqual(run({"subagent_type": "posthog:error-analyzer", "prompt": "p"}), (0, ""))

    def test_builtins_with_their_own_model_left_alone_unless_overridden(self):
        for st in ("claude-code-guide", "statusline-setup", "web-fetch"):
            self.assertEqual(run({"subagent_type": st, "prompt": "p"}), (0, ""), st)
            self.assertEqual(filled(run({"subagent_type": st, "prompt": "p"}, agents={st: None})), "sonnet", st)

    def test_pinned_agent_in_subfolder_found(self):
        self.assertEqual(run({"subagent_type": "deep"}, agents={"sub/deep": "opus"}), (0, ""))

    def test_project_agent_found_from_a_subdirectory(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo, home = Path(tmp, "repo"), Path(tmp, "home")
            deep = repo / "packages" / "api"
            for d in (deep, repo / ".git", repo / ".claude" / "agents", home):
                d.mkdir(parents=True)
            (repo / ".claude" / "agents" / "deep.md").write_text("---\nname: deep\nmodel: opus\n---\n")
            (repo / ".claude" / "agents" / "bad.md").write_bytes(b"\xff\xfe")
            env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CONFIG_DIR"}
            env.update(HOME=str(home), CLAUDE_PLUGIN_ROOT=str(ROOT))
            payload = json.dumps({"tool_name": "Agent", "tool_input": {"subagent_type": "deep"}, "cwd": str(deep)})
            p = subprocess.run([sys.executable, HOOK], input=payload, env=env, capture_output=True, text=True)
            self.assertEqual((p.returncode, p.stdout), (0, ""))

    def test_other_tools_and_bad_input_ignored(self):
        self.assertEqual(run({}, tool="Read")[0], 0)
        self.assertEqual(run("x")[0], 0)
        self.assertEqual(run({"subagent_type": 5})[0], 0)


if __name__ == "__main__":
    unittest.main()
