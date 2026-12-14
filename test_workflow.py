import tempfile
import unittest
from datetime import date
from pathlib import Path

import workflow as v

OPEN = "- [ ] Review ^a\n    detail:: Keep\n"
DONE = "- [x] Filed ^b\n    @stage:now\n"
GOOD = "## Owner\n" + OPEN + DONE
NOTE = "## Now\n- **Status:** Ready\n- **Last verified:** 2026-01-05\n"


class Checks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in ["daily", "projects", "tasks"]:
            (self.root / name).mkdir()
        self.queue = self.root / "tasks/NEXT_ACTIONS.md"
        self.queue.write_text(GOOD)
        self.note = self.root / "projects/Example.md"
        self.note.write_text(NOTE)
        (self.root / "daily/2026-01-05.md").write_text("- [writer] Done")

    def report(self):
        return v.inspect(self.root, date(2026, 1, 5), 2)

    def test_fenced_status(self):
        self.note.write_text("```md\n" + NOTE + "```\n")
        self.assertIn("missing_or_duplicate_now", self.report()["issues"])

    def test_no_false_log(self):
        for sample in (
            "- [x] done",
            "- [X] done",
            "- [me]  ",
            "~~~\n- [me] example\n~~~",
        ):
            (self.root / "daily/2026-01-05.md").write_text(sample)
            self.assertEqual(self.report()["unstamped"], ["2026-01-05"])

    def test_nested(self):
        with self.assertRaises(ValueError):
            v.records(GOOD + "  - [ ] hidden ^a\n")

    def test_section_intro(self):
        section = "## Me\n### Later\n\nReview these next week.\n"
        self.assertEqual(v.records(section + OPEN), v.records("## Me\n" + OPEN))
        with self.assertRaises(ValueError):
            v.records(section + "- [!] invalid\n" + OPEN)

    def test_gap(self):
        r = self.report()
        self.assertEqual(r["missing_daily"], ["2026-01-04"])
        self.assertEqual(
            (r["peak_stamps"], r["closed"], r["open_after_closed"]), (1, 1, 0)
        )
        self.assertFalse(r["issues"])

    def test_dates(self):
        for then, error in [
            ("2025-12-01", "stale"),
            ("2026-01-06", "future"),
            ("2026-02-30", "missing_or_invalid_date"),
        ]:
            self.note.write_text(NOTE.replace("2026-01-05", then))
            self.assertIn(error, self.report()["issues"])

    def test_context(self):
        (self.root / "projects/Other.md").write_text("---\ntype: review\n---\n")
        self.note.write_text(NOTE + "a" * 1500)
        self.assertEqual(self.report()["issues"], {"oversize": 1})
        self.note.write_text(NOTE + NOTE)
        self.assertIn("missing_or_duplicate_now", self.report()["issues"])

    def test_queue(self):
        old = "## Owner\n" + DONE + OPEN
        self.assertTrue(v.same_queue(old, GOOD))
        for new in [
            GOOD.replace("Keep", "Lost"),
            GOOD.replace("Owner", "Other"),
            GOOD + OPEN,
            GOOD.replace("^a", "^z"),
            GOOD.replace("[ ]", "[x]"),
        ]:
            self.assertFalse(v.same_queue(old, new))
        second = OPEN.replace("^a", "^c")
        self.assertFalse(
            v.same_queue(GOOD + second, "## Owner\n" + second + OPEN + DONE)
        )
        self.queue.write_text(old + OPEN)
        self.assertEqual(self.report()["duplicate_ids"], 1)
        self.assertEqual(self.report()["open_after_closed"], 2)

    def test_orphan(self):
        for q in [
            "## Owner\n- [!] important\n" + OPEN,
            GOOD + "## Other\n    misplaced",
            GOOD + "### Other\n    misplaced",
        ]:
            with self.assertRaises(ValueError):
                v.same_queue(q, GOOD)

    def test_empty(self):
        (self.root / "daily/2026-01-04.md").write_text("")
        self.assertEqual(self.report()["unstamped"], ["2026-01-04"])
        self.assertNotIn("by_project", self.report())

    def test_link(self):
        self.note.unlink()
        self.note.symlink_to(self.queue)
        with self.assertRaises(ValueError):
            self.report()

    def test_malformed(self):
        for text in ["", "- [ ] item", "## Owner\n- [!] strange"]:
            with self.assertRaises(ValueError):
                v.records(text)


if __name__ == "__main__":
    unittest.main()
