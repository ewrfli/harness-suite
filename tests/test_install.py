"""Run the installers from an isolated distribution without external skills."""
import os
import json
import sys
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class InstallTest(unittest.TestCase):
    def check_install(self, command, target_flag, legacy_flag):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "sample project"
            project.mkdir()
            dist = project / "suite"
            dist.mkdir()
            for folder in ("workflow", "setup", "review-skills", "agents", "hooks"):
                shutil.copytree(ROOT / folder, dist / folder)
            for file in ("install.sh", "install.ps1", "AGENTS.md", "CLAUDE.md",
                         "REVIEW.md", "LICENSE-Superpowers-ZH"):
                shutil.copy2(ROOT / file, dist / file)
            skills = project / ".claude/skills"
            for legacy in (None, "custom rules and superpowers:brainstorming",
                           "custom rules and implementation.md / verification.md"):
                rules = project / "CLAUDE.md"
                if legacy:
                    rules.write_text(legacy)
                args = [legacy_flag] if legacy else []
                result = subprocess.run([*command, target_flag, str(project), *args],
                                        cwd=project, check=True, capture_output=True, text=True)
                self.assertNotIn("superpowers", result.stdout.lower())
                path = project / ".claude/settings.json"
                settings = json.loads(path.read_text())
                hooks = settings["hooks"]
                self.assertEqual(len(hooks["PreToolUse"]), 2)
                self.assertEqual(len(hooks["PostToolUse"]), 1)
                if legacy:
                    self.assertEqual(settings["permissions"], {"deny": ["Read(.env)"]})
                    self.assertEqual(hooks["Stop"], [{"hooks": []}])
                else:
                    (project / "openspec/changes/archive").mkdir(parents=True)
                    for group in hooks["PreToolUse"]:
                        payload = {"tool_input": {"command": "ls", "file_path": str(project / "sql/init.sql")}}
                        output = subprocess.check_output(
                            ["bash", "-c", group["hooks"][0]["command"]], cwd=dist,
                            env=dict(os.environ, CLAUDE_PROJECT_DIR=str(project)),
                            input=json.dumps(payload).encode())
                        expected = "ask" if group["matcher"] == "Bash" else "deny"
                        self.assertEqual(json.loads(output)["hookSpecificOutput"]["permissionDecision"],
                                         expected)
                    settings["permissions"] = {"deny": ["Read(.env)"]}
                    hooks["Stop"] = [{"hooks": []}]
                    path.write_text(json.dumps(settings))
                self.assertEqual((skills / "harness-archive/sync_specs.py").read_bytes(),
                                 (dist / "workflow/archive/sync_specs.py").read_bytes())
                for source in (dist / "workflow").glob("*/SKILL.md"):
                    installed = skills / ("harness-" + source.parent.name) / "SKILL.md"
                    self.assertEqual(installed.read_bytes(), source.read_bytes())
                    self.assertNotIn("superpowers:", installed.read_text().lower())
                self.assertEqual((skills / "LICENSE-Superpowers-ZH").read_bytes(),
                                 (dist / "LICENSE-Superpowers-ZH").read_bytes())
                self.assertTrue((project / ".claude/agents/reviewer.md").is_file())
                for name in ("prepare-review", "spring-architecture-review", "sql-risk-review"):
                    self.assertTrue((skills / name / "SKILL.md").is_file())
                if legacy:
                    self.assertEqual(legacy, rules.read_text())
                    self.assertIn("CLAUDE.md", result.stdout)
                    self.assertTrue("内置工作流程" in result.stdout or "bundled workflow" in result.stdout)
                else:
                    self.assertNotIn("superpowers:", rules.read_text().lower())
                (skills / "harness-apply/SKILL.md").write_text("old version")

    def test_archive_is_not_active(self):
        with tempfile.TemporaryDirectory() as tmp:
            changes = Path(tmp) / "openspec/changes"
            for folder, decision in [("archive/old", "ask"), ("current", "allow")]:
                (changes / folder).mkdir(parents=True)
                result = subprocess.check_output(
                    [sys.executable, str(ROOT / "hooks/ensure_change_context.py")],
                    cwd=tmp, input=b'{"tool_input":{"command":"ls"}}')
                self.assertEqual(json.loads(result)["hookSpecificOutput"]["permissionDecision"],
                                 decision)

    def test_bash(self):
        self.check_install(["bash", "suite/install.sh"], "--target", "--skip-superpowers")

    @unittest.skipUnless(shutil.which("pwsh"), "PowerShell unavailable")
    def test_powershell(self):
        self.check_install(["pwsh", "-NoProfile", "-File", "suite/install.ps1"],
                           "-Target", "-SkipSuperpowers")


if __name__ == "__main__":
    unittest.main()
