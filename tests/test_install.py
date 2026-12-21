"""Run the installers from an isolated distribution without external skills."""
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

    def test_bash(self):
        self.check_install(["bash", "suite/install.sh"], "--target", "--skip-superpowers")

    @unittest.skipUnless(shutil.which("pwsh"), "PowerShell unavailable")
    def test_powershell(self):
        self.check_install(["pwsh", "-NoProfile", "-File", "suite/install.ps1"],
                           "-Target", "-SkipSuperpowers")


if __name__ == "__main__":
    unittest.main()
