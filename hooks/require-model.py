#!/usr/bin/env python3
"""PreToolUse hook: stop Agent dispatches from silently inheriting the
session model.

- `model` passed, or a pinned routing agent named: allow.
- `fork`: allow (a fork reuses the parent's cache by design and ignores model).
- bare `Explore`: the built-in runs on the session model, and a plugin agent
  cannot override it (plugin agents are namespaced `model-router:Explore`), so
  rewrite the call to `model: haiku`.
- anything else with no model: block (exit 2, stderr goes to Claude).

Contract: https://code.claude.com/docs/en/hooks (PreToolUse, updatedInput
replaces the whole input) and https://code.claude.com/docs/en/sub-agents.
"""
import json
import sys

PREFIX = "model-router:"
PINNED = {"scan", "Explore", "build", "reason", "frontier-review"}

try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)

if not isinstance(data, dict) or data.get("tool_name") not in ("Agent", "Task"):
    sys.exit(0)

inp = data.get("tool_input")
if not isinstance(inp, dict):
    sys.exit(0)
st = inp.get("subagent_type") or ""
model = inp.get("model")

# "inherit" is the silent session-model default this hook exists to stop.
if (isinstance(model, str) and model and model != "inherit") or st == "fork":
    sys.exit(0)

if st.startswith(PREFIX) and st[len(PREFIX):] in PINNED:
    sys.exit(0)

if st == "Explore":
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "allow",
            "permissionDecisionReason": "efficient-claude: built-in Explore pinned to haiku",
            "updatedInput": {**inp, "model": "haiku"},
        }
    }))
    sys.exit(0)

# Bare pinned names resolve only when the user copied the agents into
# ~/.claude/agents (skills-dir install); those copies carry their own model.
if st in PINNED:
    sys.exit(0)

sys.stderr.write(
    "efficient-claude: this Agent call has no `model` and would inherit the "
    "session model. Pass model: haiku | sonnet | opus | fable per the routing "
    "table, or use a pinned agent (" + ", ".join(PREFIX + a for a in sorted(PINNED)) + ").\n"
)
sys.exit(2)
