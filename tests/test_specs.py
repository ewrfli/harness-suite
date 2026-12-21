import tempfile
import unittest
from pathlib import Path

from workflow.archive.sync_specs import sync


def delta(action, name, result):
    return (f"## {action} Requirements\n\n### Requirement: {name}\n"
            f"System SHALL {result}.\n\n#### Scenario: success\n- **THEN** {result}\n")


class SpecTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name) / "openspec"
        self.change = root / "changes/demo"
        self.change.mkdir(parents=True)
        self.source = self.change / "specs/users/spec.md"
        self.target = root / "specs/users/spec.md"

    def plan(self, content):
        self.source.parent.mkdir(parents=True, exist_ok=True)
        self.source.write_text(content)
        sync(self.change, True)

    def test_lifecycle(self):
        self.plan(delta("ADDED", "query", "return ID") + delta("ADDED", "login", "allow"))
        self.assertFalse(self.target.exists())
        sync(self.change, False)
        self.plan(delta("MODIFIED", "query", "return name"))
        sync(self.change, False)
        sync(self.change, False)
        result = self.target.read_text()
        self.assertEqual(result.count("Requirement: query"), 1)
        self.assertIn("return name", result)
        self.assertNotIn("return ID", result)
        self.assertIn("Requirement: login", result)
        self.plan(delta("REMOVED", "login", "removed"))
        sync(self.change, False)
        self.assertNotIn("Requirement: login", self.target.read_text())

    def test_conflict_before_any_write(self):
        other = self.change / "specs/accounts/spec.md"
        other.parent.mkdir(parents=True)
        other.write_text(delta("ADDED", "balance", "show balance"))
        self.plan(delta("ADDED", "query", "return ID"))
        self.target.parent.mkdir(parents=True)
        self.target.write_text("concurrent edit")
        with self.assertRaises(ValueError):
            sync(self.change, False)
        self.assertEqual(self.target.read_text(), "concurrent edit")
        self.assertFalse((self.target.parents[1] / "accounts/spec.md").exists())

    def test_legacy_and_missing_delta(self):
        sync(self.change, False)
        self.assertFalse(self.target.exists())
        self.plan(delta("ADDED", "query", "return ID"))
        self.source.unlink()
        with self.assertRaises((ValueError, FileNotFoundError)):
            sync(self.change, False)
        self.assertFalse(self.target.exists())
