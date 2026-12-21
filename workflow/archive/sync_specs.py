"""Apply the Harness subset of OpenSpec deltas before moving a change."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import tempfile


def sections(text, level):
    parts = re.split(r"^" + "#" * level + r"[ \t]+([^\n]+)\n?", text, flags=re.M)
    return parts[0], list(zip(parts[1::2], parts[2::2]))


def requirements(text):
    prefix, items = sections(text, 3)
    if prefix.strip():
        raise ValueError("Unexpected text before Requirement")
    result = {}
    for heading, body in items:
        if not heading.startswith("Requirement: "):
            raise ValueError(f"Unsupported heading: {heading}")
        name = heading[len("Requirement: "):].strip()
        if not name or name in result:
            raise ValueError(f"Invalid or duplicate Requirement: {name}")
        result[name] = body.strip()
    return result


def merge(capability, original, delta):
    if re.search(r"^\s*(?:```|~~~)", original + "\n" + delta, re.M):
        raise ValueError("Fenced blocks need manual review")
    if not original:
        original = f"# {capability} Specification\n\n## Requirements\n"
    intro, blocks = sections(original, 2)
    bodies = [body for title, body in blocks if title == "Requirements"]
    if len(bodies) != 1:
        raise ValueError("Expected one ## Requirements section")
    current = requirements(bodies[0])
    prefix, changes = sections(delta, 2)
    if not changes or (prefix.strip() and not re.fullmatch(r"# .+", prefix.strip())):
        raise ValueError("Invalid delta header")
    seen = set()
    for action, body in changes:
        if action not in ("ADDED Requirements", "MODIFIED Requirements", "REMOVED Requirements"):
            raise ValueError(f"Unsupported operation: {action}")
        entries = requirements(body)
        if not entries:
            raise ValueError(f"Empty section: {action}")
        for name, content in entries.items():
            if name in seen or (name in current) == action.startswith("ADDED"):
                raise ValueError(f"Conflicting {action}: {name}")
            seen.add(name)
            if action.startswith("REMOVED"):
                del current[name]
            else:
                if not re.search(r"^#### Scenario: \S", content, re.M):
                    raise ValueError(f"Missing scenario: {name}")
                current[name] = content

    updated = "\n" + "".join(f"### Requirement: {n}\n{v}\n\n" for n, v in current.items())
    return intro + "".join(f"## {title}\n" + (updated if title == "Requirements" else body)
                           for title, body in blocks)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def sync(change, prepare):
    change = Path(change).absolute()
    manifest = change / "spec-baseline.json"
    specs = change / "specs"
    targets = change.parent.parent / "specs"
    if change.parent.name != "changes" or change.name == "archive" or not change.is_dir():
        raise ValueError("Expected openspec/changes/<change-id>")
    if targets.is_symlink() or specs.is_symlink() or manifest.is_symlink():
        raise ValueError("Unexpected symlink")
    saved = {}
    if not prepare and manifest.exists():
        saved = json.loads(manifest.read_text(encoding="utf-8"))
    baseline = {}
    updates = {}
    for folder in sorted(specs.iterdir()) if specs.exists() else []:
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", folder.name) or folder.is_symlink():
            raise ValueError(f"Invalid capability: {folder}")
        target = targets / folder.name / "spec.md"
        source = folder / "spec.md"
        if target.parent.is_symlink() or target.is_symlink() or source.is_symlink():
            raise ValueError(f"Unexpected symlink: {folder.name}")
        original = target.read_text(encoding="utf-8") if target.exists() else ""
        delta = source.read_text(encoding="utf-8")
        if not prepare:
            before, delta_hash, after = saved.get(folder.name, (None, None, None))
            if digest(delta) != delta_hash or digest(original) not in (before, after):
                raise ValueError(f"Specs changed or missing baseline: {folder.name}")
            if digest(original) == after:
                continue  # Retry after an interrupted archive.
        new = merge(folder.name, original, delta)
        baseline[folder.name] = [digest(original), digest(delta), digest(new)]
        updates[target] = (original if target.exists() else None, new)

    if prepare:
        manifest.write_text(json.dumps(baseline, indent=2) + "\n", encoding="utf-8")
        return
    if set(saved) != ({p.name for p in specs.iterdir()} if specs.exists() else set()):
        raise ValueError("Delta set changed since planning")

    written = {}
    try:
        for target, (old, new) in updates.items():
            target.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=target.parent,
                                             delete=False) as f:
                f.write(new)
            Path(f.name).replace(target)
            written[target] = old
            print(target)
    except OSError:
        for target, old in written.items():
            if old is None:
                target.unlink()
            else:
                target.write_text(old, encoding="utf-8")
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("change")
    parser.add_argument("--prepare", action="store_true")
    args = parser.parse_args()
    sync(args.change, args.prepare)
