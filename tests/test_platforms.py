import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import install

ROOT = install.ROOT


class Platforms(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name).resolve() / "示例 project"
        self.project.mkdir()

    def invoke(self, *args, ok=True):
        result = subprocess.run(["bash", str(ROOT / "install.sh"), *args],
                                cwd=self.project, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        return result.stdout

    def snapshot(self, folder):
        return {p.relative_to(folder): p.read_bytes() for p in folder.rglob("*") if p.is_file()}

    def test_retire_only_managed_unchanged_reviews(self):
        self.invoke("--claude")
        manifest = self.project / install.MANIFEST
        hashes = json.loads(manifest.read_bytes())
        paths = []
        for base in (".agents", ".claude"):
            name = base + "/skills/prepare-review/SKILL.md"
            path = self.project / name
            path.parent.mkdir()
            path.write_bytes(b"old")
            hashes[name] = install.digest(b"old")
            paths.append(path)
        custom = ".agents/skills/sql-risk-review/SKILL.md"
        file = self.project / custom
        file.parent.mkdir()
        file.write_bytes(b"custom")
        hashes[custom] = install.digest(b"old")
        manifest.write_text(json.dumps(hashes))
        before = self.snapshot(self.project)
        self.assertIn("Remove", self.invoke("--dry-run"))
        self.assertEqual(before, self.snapshot(self.project))
        changes, _ = install.plan(self.project, False, False)
        original = install.replace

        def fail_manifest(path, data, mode):
            if path == manifest:
                raise OSError("manifest failure")
            original(path, data, mode)

        with patch.object(install, "replace", fail_manifest), self.assertRaises(OSError):
            install.apply(self.project, changes)
        self.assertEqual(before, self.snapshot(self.project))
        self.invoke()
        self.assertFalse(paths[0].exists())
        self.assertTrue(paths[1].exists())
        reviewer = self.project / ".claude/skills/harness-review/SKILL.md"
        reviewer.write_text("use prepare-review")
        self.invoke("--claude")
        self.assertTrue(paths[1].exists())
        self.invoke("--claude", "--force")
        self.assertFalse(paths[1].exists())
        self.assertEqual(file.read_bytes(), b"custom")
        self.assertIn(custom, json.loads(manifest.read_bytes()))

    def test_preview_and_invalid_option(self):
        target = self.project / "absent"
        self.assertIn("CLAUDE.md", self.invoke("--dry-run", "--claude", "--target", str(target)))
        self.invoke("--clau", ok=False)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_modes(self):
        tar = self.project / "harness-suite.tar.gz"
        tar.write_bytes(b"keep")
        self.invoke()
        self.assertFalse((self.project / ".claude").exists())
        self.assertFalse((self.project / "CLAUDE.md").exists())
        self.assertTrue((self.project / "AGENTS.md").is_file())
        self.assertTrue((self.project / "REVIEW.md").is_file())
        self.invoke("--claude")
        self.assertEqual(tar.read_bytes(), b"keep")
        self.assertEqual(self.snapshot(self.project / ".agents/skills"),
                         self.snapshot(self.project / ".claude/skills"))
        before = self.snapshot(self.project)
        self.invoke()
        self.invoke("--claude")
        self.assertEqual(before, self.snapshot(self.project))

    def test_customizations_and_force(self):
        for name in ["AGENTS.md", "REVIEW.md", ".agents/skills/user/SKILL.md",
                     ".agents/skills/harness-plan/SKILL.md", ".claude/settings.json"]:
            path = self.project / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("custom")
        self.assertIn("Conflict", self.invoke())
        self.invoke()
        self.assertEqual((self.project / "AGENTS.md").read_text(), "custom")
        self.assertEqual((self.project / ".agents/skills/harness-plan/SKILL.md").read_text(), "custom")
        self.invoke("--force")
        self.assertEqual((self.project / "AGENTS.md").read_bytes(), (ROOT / "AGENTS.md").read_bytes())
        self.assertEqual((self.project / ".agents/skills/user/SKILL.md").read_text(), "custom")
        self.assertEqual((self.project / ".claude/settings.json").read_text(), "custom")

    def test_keep_legacy_claude_rules_when_agents_conflicts(self):
        agents = self.project / "AGENTS.md"
        agents.write_bytes(b"custom rules")
        old = self.project / "CLAUDE.md"
        old.write_bytes(b"legacy architecture and transaction rules")
        record = self.project / install.MANIFEST
        record.parent.mkdir()
        record.write_text(json.dumps({"CLAUDE.md": install.digest(old.read_bytes())}))
        self.assertIn("Conflict (kept): CLAUDE.md", self.invoke("--claude"))
        self.assertEqual(old.read_bytes(), b"legacy architecture and transaction rules")

    def test_change_python_runner(self):
        self.invoke("--claude")
        settings = self.project / ".claude/settings.json"
        expected = settings.read_bytes()
        runner = b"python " if os.name == "nt" else b"python3 "
        other = b"python3 " if os.name == "nt" else b"python "
        settings.write_bytes(expected.replace(runner, other))
        self.assertNotEqual(settings.read_bytes(), expected)
        self.invoke("--claude")
        self.assertEqual(settings.read_bytes(), expected)

    def test_failed_compile(self):
        subprocess.run(["git", "init", "-q"], cwd=self.project, check=True)
        (self.project / "build.gradle").touch()
        wrapper = self.project / "gradlew"
        wrapper.write_bytes(b"#!/bin/sh\nexit 1\n")
        wrapper.chmod(0o700)
        result = subprocess.run(["bash", str(ROOT / "hooks/run_checks.sh")],
                                cwd=self.project, capture_output=True)
        self.assertEqual(result.returncode, 2)

    def test_managed_upgrade(self):
        self.invoke()
        path = self.project / "AGENTS.md"
        path.write_bytes(b"previous managed version")
        record = self.project / install.MANIFEST
        hashes = json.loads(record.read_bytes())
        hashes["AGENTS.md"] = install.digest(path.read_bytes())
        record.write_text(json.dumps(hashes))
        self.invoke()
        self.assertEqual(path.read_bytes(), (ROOT / "AGENTS.md").read_bytes())

    def test_bad_settings_preflight(self):
        settings = self.project / ".claude/settings.json"
        settings.parent.mkdir()
        settings.write_text("not json")
        self.invoke("--claude", "--force", ok=False)
        self.assertEqual(self.snapshot(self.project), {Path(".claude/settings.json"): b"not json"})

    def test_rollback(self):
        old = self.project / "AGENTS.md"
        old.write_bytes(b"old")
        changes, _ = install.plan(self.project, True, True)
        real = os.replace

        def fail_once(src, dest):
            if dest.name == "settings.json":
                raise OSError("injected failure")
            real(src, dest)

        with patch("install.os.replace", side_effect=fail_once), self.assertRaises(OSError):
            install.apply(self.project, changes)
        self.assertEqual(list(self.project.iterdir()), [old])
        self.assertEqual(old.read_bytes(), b"old")

    def test_symlink_not_followed(self):
        other = self.project / "other"
        other.mkdir()
        try:
            (self.project / ".agents").symlink_to(other, target_is_directory=True)
        except OSError:
            self.skipTest("symlinks unavailable")
        self.invoke("--force", ok=False)
        self.assertEqual(list(other.iterdir()), [])

    def test_skills_and_rules(self):
        self.invoke("--claude")
        for path in (self.project / ".agents/skills").glob("*/SKILL.md"):
            body = path.read_text(encoding="utf-8")
            self.assertTrue(body.startswith(f"---\nname: {path.parent.name}\ndescription: "))
            self.assertNotRegex(body, r"\.claude/skills|AskUserQuestion|\$ARGUMENTS")
        self.assertNotIn("model:", (self.project / "REVIEW.md").read_text(encoding="utf-8"))
        self.assertTrue((self.project / "CLAUDE.md").read_bytes().startswith(b"@AGENTS.md"))
        for stage in ("plan", "archive"):
            body = (self.project / f".agents/skills/harness-{stage}/SKILL.md").read_text(encoding="utf-8")
            self.assertIn(".agents/skills/harness-archive/sync_specs.py", body)

    def test_hooks_defer_to_permissions(self):
        def run(name, **args):
            return subprocess.check_output([sys.executable, str(ROOT / "hooks" / name)],
                                           cwd=self.project, input=json.dumps({"tool_input": args}).encode())
        self.assertEqual(run("guard_write.py", file_path="src/main.py"), b"")
        self.assertEqual(run("ensure_change_context.py", command="git status"), b"")
        self.assertIn(b'"ask"', run("ensure_change_context.py", command="git status && ls"))
        for path in ["sql/x", "secrets/key", "infra/x", "deploy/x", "src/main/resources/db/x",
                     "src/main/resources/application-test.yml", "src/main/resources/bootstrap.yml"]:
            self.assertIn(b'"deny"', run("guard_write.py", file_path=path))

    @unittest.skipUnless(shutil.which("pwsh"), "PowerShell unavailable")
    def test_powershell_matches_bash(self):
        peer = self.project.parent / "peer"
        cmd = ["pwsh", "-NoProfile", "-File", str(ROOT / "install.ps1"), "-Target", str(peer)]
        subprocess.check_output(cmd + ["-Claude", "-DryRun"])
        self.assertFalse(peer.exists())
        for ps, bash in [([], []), (["-Claude"], ["--claude"])]:
            subprocess.check_output(cmd + ps)
            self.invoke(*bash)
            self.assertEqual(self.snapshot(peer), self.snapshot(self.project))
