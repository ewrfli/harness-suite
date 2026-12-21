"""Merge Harness hooks into Claude project settings during installation."""
import json
import os


def merged_settings(original):
    settings = json.loads(original.decode("utf-8-sig")) if original is not None else {}
    if not isinstance(settings, dict):
        raise ValueError("Expected an object in .claude/settings.json")
    changed = False
    events = settings.setdefault("hooks", {})
    candidates = ("python", "python3", "py -3") + tuple("python3." + str(i) for i in range(6, 16))
    python = os.environ.get("HARNESS_PYTHON", "python" if os.name == "nt" else "python3")
    if python not in candidates:
        raise ValueError("Invalid Python command")
    for event, matcher, runner, script in [
        ("PreToolUse", "Edit|Write", python, "guard_write.py"),
        ("PreToolUse", "Bash", python, "ensure_change_context.py"),
        ("PostToolUse", "Edit|Write", "bash", "run_checks.sh"),
    ]:
        groups = events.setdefault(event, [])
        relative = ".claude/hooks/" + script
        command = f'cd "$CLAUDE_PROJECT_DIR" && {runner} {relative}'
        runners = ("bash",) if runner == "bash" else candidates
        aliases = {prefix + exe + " " + relative for exe in runners
                   for prefix in ("", 'cd "$CLAUDE_PROJECT_DIR" && ')}
        found = False
        for group in groups:
            if group.get("matcher") != matcher:
                continue
            for hook in group["hooks"]:
                if hook.get("type") == "command" and hook.get("command") in aliases:
                    found = True
                    if hook["command"] != command:
                        hook["command"] = command
                        changed = True
        if found:
            continue
        changed = True
        groups.append({"matcher": matcher, "hooks": [{"type": "command", "command": command}]})

    if not changed:
        return original
    return (json.dumps(settings, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
