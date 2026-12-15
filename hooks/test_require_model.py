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


def run(tool_input, tool="Agent", agents=None, config_dir=None):
    with tempfile.TemporaryDirectory() as home:
        for name, model in (agents or {}).items():
            d = Path(home, config_dir or ".claude", "agents")
            d.mkdir(parents=True, exist_ok=True)
            line = f"model: {model}\n" if model else ""
            (d / f"{name}.md").write_text(f"---\nname: {name}\n{line}---\nbody\n")
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CONFIG_DIR"}
        env.update(HOME=home, CLAUDE_PLUGIN_ROOT=str(ROOT))
        if config_dir is not None:
            env["CLAUDE_CONFIG_DIR"] = str(Path(home, config_dir)) if config_dir else ""
        payload = json.dumps({"tool_name": tool, "tool_input": tool_input, "cwd": home})
        p = subprocess.run([sys.executable, HOOK], input=payload, env=env,
                           capture_output=True, text=True)
        return p.returncode, p.stdout


class RequireModel(unittest.TestCase):
    def test_explicit_model_allowed(self):
        self.assertEqual(run({"subagent_type": "general-purpose", "model": "sonnet"})[0], 0)

    def test_inherit_and_missing_blocked(self):
        self.assertEqual(run({"subagent_type": "general-purpose", "model": "inherit"})[0], 2)
        self.assertEqual(run({"subagent_type": "general-purpose"})[0], 2)

    def test_fork_allowed(self):
        self.assertEqual(run({"subagent_type": "fork"})[0], 0)

    def test_every_shipped_agent_pins_a_model_and_passes(self):
        manifest = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        for path in manifest["agents"]:
            st = f"{manifest['name']}:{Path(path).stem}"
            self.assertEqual(run({"subagent_type": st})[0], 0, st)
        self.assertEqual(run({"subagent_type": f"{manifest['name']}:nope"})[0], 2)

    def test_user_agent_with_model_allowed_without_blocked(self):
        self.assertEqual(run({"subagent_type": "general-purpose"}, agents={"general-purpose": "sonnet"})[0], 0)
        self.assertEqual(run({"subagent_type": "mine"}, agents={"mine": None})[0], 2)

    def test_user_agent_found_under_claude_config_dir(self):
        agents = {"general-purpose": "sonnet"}
        self.assertEqual(run({"subagent_type": "general-purpose"}, agents=agents, config_dir=".claude-alt")[0], 0)
        self.assertEqual(run({"subagent_type": "general-purpose"}, agents=agents, config_dir="")[0], 0)

    def test_builtin_explore_rewritten_unless_user_override(self):
        code, out = run({"subagent_type": "Explore", "prompt": "p"})
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["hookSpecificOutput"]["updatedInput"],
                         {"subagent_type": "Explore", "prompt": "p", "model": "haiku"})
        self.assertEqual(run({"subagent_type": "Explore"}, agents={"Explore": "haiku"}), (0, ""))

    def test_other_tools_and_bad_input_ignored(self):
        self.assertEqual(run({}, tool="Read")[0], 0)
        self.assertEqual(run("x")[0], 0)


if __name__ == "__main__":
    unittest.main()
