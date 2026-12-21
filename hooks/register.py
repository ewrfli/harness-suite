"""Merge Harness hooks into Claude project settings during installation."""
import json
import os
from pathlib import Path
import sys
import tempfile


def register(project):
    directory = Path(project) / ".claude"
    path = directory / "settings.json"
    if path.exists():
        settings = json.loads(path.read_text(encoding="utf-8-sig"))
    else:
        names = "setup propose plan apply review archive knowledge grillme".split()
        settings = {"commands": {"harness": {n: "harness-" + n for n in names}}}

    events = settings.setdefault("hooks", {})
    python = "python" if os.name == "nt" else "python3"
    for event, matcher, runner, script in [
        ("PreToolUse", "Edit|Write", python, "guard_write.py"),
        ("PreToolUse", "Bash", python, "ensure_change_context.py"),
        ("PostToolUse", "Edit|Write", "bash", "run_checks.sh"),
    ]:
        if not (directory / "hooks" / script).is_file():
            raise FileNotFoundError(script)
        groups = events.setdefault(event, [])
        relative = ".claude/hooks/" + script
        command = f'cd "$CLAUDE_PROJECT_DIR" && {runner} {relative}'
        if any(group.get("matcher") == matcher and
               any(h.get("type") == "command" and h.get("command") in
                   (command, f"{runner} {relative}") for h in group["hooks"])
               for group in groups):
            continue
        groups.append({"matcher": matcher, "hooks": [{"type": "command", "command": command}]})

    with tempfile.NamedTemporaryFile(dir=directory, delete=False, mode="w", encoding="utf-8") as f:
        json.dump(settings, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(f.name, path)


if __name__ == "__main__":
    register(sys.argv[1])
