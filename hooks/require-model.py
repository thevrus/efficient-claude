#!/usr/bin/env python3
"""PreToolUse hook: stop Agent dispatches from silently inheriting the
session model.

Allowed: a call that passes `model`, a fork (it reuses the parent's cache by
design), or a named agent whose definition pins a `model`. A built-in with a
safe cheap default (Explore) is rewritten to that model, since a plugin agent
cannot override a built-in. Anything else is blocked so Claude picks a tier.

Contract: https://code.claude.com/docs/en/hooks (PreToolUse; updatedInput
replaces the whole input) and https://code.claude.com/docs/en/sub-agents
(agent precedence, plugin agents namespaced as <plugin>:<name>).
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PLUGIN_ROOT") or Path(__file__).resolve().parent.parent)
BUILTIN_DEFAULT = {"Explore": "haiku"}


def frontmatter(path):
    try:
        m = re.match(r"---\n(.*?)\n---", path.read_text(), re.S)
    except OSError:
        return {}
    return dict(re.findall(r"^(\w+):\s*(.+?)\s*$", m.group(1), re.M)) if m else {}


def plugin():
    try:
        manifest = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        return manifest["name"], [ROOT / p for p in manifest.get("agents", [])]
    except (OSError, ValueError, KeyError):
        return "model-router", []


def pins_model(files, name):
    """First definition named `name` wins, mirroring scope precedence."""
    for f in files:
        fm = frontmatter(f)
        if fm.get("name", f.stem) == name:
            return fm.get("model", "inherit") != "inherit"
    return None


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

    st = inp.get("subagent_type") or ""
    if inp.get("model") not in (None, "", "inherit") or st == "fork":
        return 0

    name, plugin_agents = plugin()
    if st.startswith(name + ":"):
        pinned = pins_model(plugin_agents, st[len(name) + 1:])
    else:
        cwd = Path(data.get("cwd") or os.getcwd())
        user = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
        dirs = [cwd / ".claude" / "agents", user / "agents"]
        pinned = pins_model([f for d in dirs if d.is_dir() for f in sorted(d.glob("*.md"))], st)
    if pinned:
        return 0

    if pinned is None and st in BUILTIN_DEFAULT:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "allow",
            "permissionDecisionReason": f"efficient-claude: built-in {st} pinned to {BUILTIN_DEFAULT[st]}",
            "updatedInput": {**inp, "model": BUILTIN_DEFAULT[st]},
        }}))
        return 0

    sys.stderr.write(
        "efficient-claude: this Agent call has no `model` and would inherit the "
        "session model. Pass model: haiku | sonnet | opus | fable per the routing "
        "table, or use an agent that pins one (" + ", ".join(
            f"{name}:{p.stem}" for p in plugin_agents) + ").\n"
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
