"""Check the hand-off between the Markdown templates shipped with Harness."""
import re
import unittest
from pathlib import Path

WORKFLOW = Path(__file__).resolve().parents[1] / "workflow"


def skill(stage):
    return (WORKFLOW / stage / "SKILL.md").read_text(encoding="utf-8")


class WorkflowTest(unittest.TestCase):
    def test_task_template_survives_handoff(self):
        templates = re.findall(r"^```markdown\n(.*?)^```", skill("plan"), re.M | re.S)
        tasks, = [t for t in templates if "# 执行任务" in t]
        # Links to the two sections must resolve even after a plan is regenerated.
        sections = set(re.findall(r"^## (.+)$", tasks, re.M))
        for section in ("执行与验证", "验收检查点"):
            self.assertIn(section, sections)
            for stage in ("apply", "review", "archive"):
                self.assertIn(f"tasks.md#{section}", skill(stage))
        self.assertEqual(tasks.count("- [x]"), 0)

    def test_legacy_records_are_read_only_inputs(self):
        for stage in ("apply", "review", "archive"):
            current, marker, compatibility = skill(stage).partition("## 旧格式兼容")
            self.assertTrue(marker, stage)
            for path in ("implementation.md", "verification.md"):
                self.assertNotIn(path, current)
                self.assertIn(path, compatibility)

    def test_no_upstream_runtime_dependencies(self):
        for stage in ("plan", "apply", "review", "archive"):
            self.assertNotRegex(skill(stage), r"(?i)superpowers:|docs/superpowers/|\.superpowers/|\.\./[^/]+/scripts/")


if __name__ == "__main__":
    unittest.main()
