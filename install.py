"""Shared project installer. Build and validate the entire plan before writing."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
MANIFEST = ".agents/harness-manifest.json"
STAGES = "propose plan apply review archive knowledge grillme".split()
RETIRED_REVIEWS = "prepare-review spring-architecture-review sql-risk-review".split()
HOOKS = "guard_write.py ensure_change_context.py run_checks.sh".split()


def resources(claude):
    for name in ("AGENTS.md", "REVIEW.md"):
        yield name, name
    skills = {"harness-setup": "setup"}
    skills.update({"harness-" + s: "workflow/" + s for s in STAGES})
    for base in ([".agents", ".claude"] if claude else [".agents"]):
        prefix = base + "/skills/"
        yield prefix + "LICENSE-Superpowers-ZH", "LICENSE-Superpowers-ZH"
        for name, source in skills.items():
            yield prefix + name + "/SKILL.md", source + "/SKILL.md"
        yield prefix + "harness-archive/sync_specs.py", "workflow/archive/sync_specs.py"
    if claude:
        yield "CLAUDE.md", "CLAUDE.md"
        yield ".claude/agents/reviewer.md", "agents/reviewer.md"
        for hook in HOOKS:
            yield ".claude/hooks/" + hook, "hooks/" + hook


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_target(root, name):
    path = root
    for part in Path(name).parts:
        path = path / part
        if path.is_symlink() or path.resolve() != path:
            raise ValueError(f"Refusing redirected destination: {path}")
        if path.exists() and path != root / name and not path.is_dir():
            raise NotADirectoryError(path)
    return path.read_bytes() if path.exists() else None


def plan(root, claude, force):
    raw = read_target(root, MANIFEST)
    hashes = json.loads(raw) if raw is not None else {}
    if not isinstance(hashes, dict) or not all(isinstance(v, str) for v in hashes.values()):
        raise ValueError(f"Invalid {MANIFEST}")
    legacy = json.loads((ROOT / "legacy-hashes.json").read_bytes())
    changes = {}
    conflicts = []
    for name, source in resources(claude):
        data = (ROOT / source).read_bytes()
        old = read_target(root, name)
        if old != data:
            # The old Claude rules may be the project's only copy of technical policy.
            if name == "CLAUDE.md" and old is not None and "AGENTS.md" in conflicts:
                conflicts.append(name)
                continue
            known = old is None or digest(old) == hashes.get(name)
            if not known and name not in hashes:
                known = digest(old.replace(b"\r\n", b"\n")) == legacy.get(name)
            if not known and not force:
                conflicts.append(name)
                continue
            changes[name] = (old, data)
        hashes[name] = digest(data)

    # Retire only unchanged files previously installed in the selected platforms.
    for base in ([".agents", ".claude"] if claude else [".agents"]):
        if base + "/skills/harness-review/SKILL.md" in conflicts:
            continue  # Custom review instructions may still use the old commands.
        for skill in RETIRED_REVIEWS:
            name = f"{base}/skills/{skill}/SKILL.md"
            if name not in hashes:
                continue
            old = read_target(root, name)
            if old is not None:
                if digest(old) != hashes[name]:
                    conflicts.append(name)
                    continue
                changes[name] = (old, None)
            del hashes[name]

    if claude:
        from hooks.register import merged_settings
        name = ".claude/settings.json"
        old = read_target(root, name)
        data = merged_settings(old)
        if data != old:
            if any(p.startswith(".claude/hooks/") for p in conflicts):
                raise ValueError("Resolve customized hooks before registration: " + ", ".join(conflicts))
            changes[name] = (old, data)
    elif (root / ".claude/skills/harness-setup").exists():
        print("Claude resources unchanged. Use --claude to update both copies.")

    updated = (json.dumps(hashes, indent=2, sort_keys=True) + "\n").encode()
    if updated != raw:
        changes[MANIFEST] = (raw, updated)
    return changes, conflicts


def replace(path, data, mode):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        staged = Path(tmp.name)
    try:
        staged.write_bytes(data)
        staged.chmod(mode)
        os.replace(staged, path)
    finally:
        try:
            staged.unlink()
        except FileNotFoundError:
            pass


def apply(root, changes):
    created = []
    written = []
    try:
        for name, (old, data) in changes.items():
            path = root / name
            if read_target(root, name) != old:
                raise ValueError(f"Changed during installation: {path}")
            for folder in reversed(path.parents):
                if not folder.exists():
                    folder.mkdir()
                    created.append(folder)
            mode = stat.S_IMODE(path.stat().st_mode) if old is not None else 0o600
            executable = name.startswith(".claude/hooks/")
            if data is None:
                path.unlink()
            else:
                replace(path, data, mode | 0o100 if executable else mode)
            written.append((path, old, mode))
    except BaseException:
        for path, old, mode in reversed(written):
            if old is None:
                path.unlink()
            else:
                replace(path, old, mode)
        for folder in reversed(created):
            folder.rmdir()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--target", type=Path, default=Path.cwd())
    parser.add_argument("--claude", action="store_true", help="also install Claude Code resources")
    parser.add_argument("--dry-run", action="store_true", help="preview without writing")
    parser.add_argument("--force", action="store_true", help="replace conflicting Harness files")
    parser.add_argument("--skip-superpowers", action="store_true", help="legacy no-op")
    args = parser.parse_args()
    root = args.target.resolve()
    if root.exists() and not root.is_dir():
        parser.error(f"Not a directory: {root}")
    try:
        changes, conflicts = plan(root, args.claude, args.force)
        print("Preview:" if args.dry_run else "Install:", root)
        for name, (old, data) in changes.items():
            print("Remove" if data is None else "Create" if old is None else "Update", name)
        for name in conflicts:
            print("Conflict (kept):", name)
        if not args.dry_run:
            apply(root, changes)
        if conflicts:
            print("Review preserved files before use. Merge custom rules and check @AGENTS.md in CLAUDE.md.")
        elif not args.dry_run:
            print("Ready. Open a new session and invoke harness-setup.")
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
