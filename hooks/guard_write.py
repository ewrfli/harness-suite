#!/usr/bin/env python3
"""Deny protected writes; leave other decisions to the normal permission policy."""
from pathlib import Path
import json
import sys
import fnmatch

data = json.load(sys.stdin)
tool_input = data.get("tool_input", {})
file_path = tool_input.get("file_path", "") or ""

# 受保护路径模式
blocked_patterns = [
    "*/src/main/resources/application*.yml",
    "*/src/main/resources/bootstrap*.yml",
    "*/src/main/resources/db/*",
    "*/sql/*",
    "*/deploy/*",
    "*/infra/*",
    "*/secrets/*"
]

path = Path(file_path.replace("\\", "/"))
paths = [path.absolute().as_posix(), path.resolve().as_posix()]
for pattern in blocked_patterns:
    if any(fnmatch.fnmatchcase(name.casefold(), pattern) for name in paths):
        print(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": f"禁止修改受保护路径: {pattern}"
            }
        }))
        sys.exit(0)
