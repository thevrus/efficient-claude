#!/usr/bin/env python3
"""PreToolUse hook: stop Agent dispatches from silently inheriting the
session model.

Left alone: a call that passes `model`, a fork (it reuses the parent's cache by
design), a named agent whose definition pins a `model`, a built-in that already
runs on its own small model, or any plugin's agent (ours all pin a model, others
are not looked up, and a filled `model` would override one they pin). A built-in
with a fixed tier (Explore on haiku, Plan on opus) is rewritten to that model,
since a plugin agent cannot override a built-in. Anything else gets a model filled in rather than
being blocked, which would cost Claude a retry turn: `opus` when the prompt
touches security, auth, money or data (the risk floor), else `sonnet`.

Contract: https://code.claude.com/docs/en/hooks (PreToolUse; updatedInput
replaces the whole input) and https://code.claude.com/docs/en/sub-agents
(agent precedence, plugin agents namespaced as <plugin>:<name>).
"""
import json
import os
import re
import sys
from pathlib import Path

# Built-in agents: the model to fill, or None to leave its own model alone.
BUILTIN = {"Explore": "haiku", "Plan": "opus",
           "claude-code-guide": None, "statusline-setup": None, "web-fetch": None}
FILL_DEFAULT = "sonnet"
FILL_RISKY = "opus"
RISKY = re.compile(
    r"(?:\b(?:o?auth(?:n|z|enticat\w*|ori[sz]\w*)?|log-?ins?|log in (?:to|as|with|form|page)|sign[- ]?(?:in|on|up)|sso|saml|jwt|"
    r"rbac|acl|access[- ]control|permission\w*|secur(?:e|ity)\w*|vulnerab\w*|exploit\w*|cve|xss|"
    r"csrf|ssrf|sqli|sql[- ]injection|sanitiz\w*|password\w*|passwd|credential\w*|secrets?|"
    r"api[- ]?keys?|(?:access|refresh|session|auth|bearer|csrf)[- ]tokens?|"
    r"session[- ](?:cookie|check|id|fixation)|(?:en|de)?crypt\w*|hmac|signature|pii|gdpr|"
    r"payments?|payouts?|billing|invoic\w*|refunds?|money|charg(?:e|es|ed|ing)\s+(?:the\s+)?(?:cards?|customers?|users?)|chargebacks?|checkout|pric(?:e|es|ing)|ledger|wallet|"
    r"stripe|subscription\w*|transaction\w*|currenc\w*|purchas\w*|migrat\w*|truncate|"
    r"data[- ]integrity|delete\s+all|drop\s+(?:the\s+)?(?:\w+\s+)?(?:table|column|database|index)|rm\s+-rf|irreversib\w*|"
    r"prod(?:uction)?\s+(?:db|database|data|deploy\w*)))\b",
    re.I,
)


def frontmatter(path):
    try:
        m = re.match(r"---\n(.*?)\n---", path.read_text(), re.S)
    except (OSError, ValueError):  # ValueError: not UTF-8
        return {}
    if not m:
        return {}
    return {k: v.strip("\"'") for k, v in re.findall(r"^(\w+):\s*(.+?)\s*$", m.group(1), re.M)}


def pins_model(files, name):
    """First definition named `name` wins, mirroring scope precedence."""
    for f in files:
        fm = frontmatter(f)
        if fm.get("name", f.stem) == name:
            return fm.get("model", "inherit") != "inherit"
    return None


def agent_dirs(cwd, user):
    """Project agents from cwd up to the repo root, nearest first, then user agents."""
    up = [cwd, *cwd.parents]
    root = next((i for i, d in enumerate(up) if (d / ".git").exists()), 0)
    return [d / ".claude" / "agents" for d in up[:root + 1]] + [user / "agents"]


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    if not isinstance(data, dict) or data.get("tool_name") not in ("Agent", "Task"):
        return 0
    inp = data.get("tool_input")
    if not isinstance(inp, dict):
        return 0

    # An omitted subagent_type means general-purpose, so look that definition up.
    st = inp.get("subagent_type") or "general-purpose"
    if not isinstance(st, str):
        return 0
    if inp.get("model") not in (None, "", "inherit") or st == "fork" or ":" in st:
        return 0

    cwd = Path(data.get("cwd") or os.getcwd())
    user = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    pinned = pins_model([f for d in agent_dirs(cwd, user) if d.is_dir()
                         for f in sorted(d.rglob("*.md"))], st)
    if pinned:
        return 0

    if pinned is None and st in BUILTIN:
        model = BUILTIN[st]
        if model is None:
            return 0
        why = f"built-in {st} pinned to {model}"
    else:
        text = f"{inp.get('description') or ''} {inp.get('prompt') or ''}"
        risky = RISKY.search(text)
        model = FILL_RISKY if risky else FILL_DEFAULT
        why = (f"no model given; filled {model}"
               + (f" (risk floor: '{risky.group(0)}')" if risky else "")
               + ". Pass model, or use a model-router agent, to choose.")
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "allow",
        "permissionDecisionReason": f"efficient-claude: {why}",
        "updatedInput": {**inp, "model": model},
    }}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
