#!/usr/bin/env python3
"""Ask outside an active change. Never grant permission on behalf of the user."""
import json
import os
import sys

data = json.load(sys.stdin)
tool_input = data.get("tool_input", {})
cmd = tool_input.get("command", "") or ""

# Only exempt exact read-only invocations, never a shell command prefix.
if cmd.strip() in {"git status", "git diff", "git log", "git show"}:
    sys.exit(0)

# 检查是否存在有效的 OpenSpec Change
change_dir = "openspec/changes"
has_change = os.path.isdir(change_dir) and any(
    x != "archive" and os.path.isdir(os.path.join(change_dir, x))
    for x in os.listdir(change_dir)
)

if not has_change:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": "当前未检测到 OpenSpec Change，请确认是否继续"
        }
    }))
    sys.exit(0)
