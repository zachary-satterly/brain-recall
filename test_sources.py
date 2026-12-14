import json
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from io import StringIO
from pathlib import Path

import sources
import vault


class SourceChecks(unittest.TestCase):
    day = date(2026, 1, 5)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.file = self.root / "SOURCES.md"
        (self.root / "daily").mkdir()
        self.note = self.root / "daily/2026-01-05.md"

    def test_missing_and_empty(self):
        self.assertEqual(sources.assess(self.root, self.day)["coverage"], "missing")
        self.file.write_text(sources.TEMPLATE)
        self.assertEqual(sources.assess(self.root, self.day)["coverage"], "empty")

    def test_states(self):
        self.file.write_text(
            sources.TEMPLATE
            + """| A | checked | 2026-01-05 | 0 |
| B | checked | 2026-01-05 | 0 |
| C | failed | 2026-01-01 | 1 |
| D | checked | 2026-01-06 | 1 |
| E | unknown | - | 7 |
| F | checked | 2026-01-01 | 3 |
"""
        )
        self.note.write_text("- [source] A — Events\n~~~\n- [source] B — Example\n~~~")
        report = sources.assess(self.root, self.day, True)
        self.assertEqual(report["coverage"], "review")
        self.assertEqual(
            list(report["by_source"].values()),
            ["checked", "unconfirmed", "failed", "future", "unknown", "stale"],
        )

    def test_boundaries_and_privacy(self):
        self.file.write_text(
            sources.TEMPLATE + "| Quiet garden | checked | 2026-01-05 | 1 |\n"
        )
        self.note.write_text("- [source] Quiet garden — Reviewed the supply list")
        self.assertEqual(
            sources.assess(self.root, date(2026, 1, 6))["coverage"], "current"
        )
        out = StringIO()
        with redirect_stdout(out):
            status = vault.main(
                ["audit", str(self.root), "--health", "--today", "2026-01-05", "--json"]
            )
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(out.getvalue())["sources"]["listed"], 1)
        self.assertNotIn("Quiet garden", out.getvalue())
        self.note.unlink()
        self.assertEqual(
            sources.assess(self.root, self.day)["counts"], {"unconfirmed": 1}
        )

    def test_invalid_input(self):
        valid = "| Garden | unknown | - | 7 |\n"
        for row in [
            valid * 2,
            "invalid",
            "| X | checked | yesterday | 1 |",
            "| X | connected | - | 1 |",
            "| X | failed | - | -1 |",
        ]:
            self.file.write_text(sources.TEMPLATE + row)
            with self.assertRaises(ValueError):
                sources.assess(self.root, self.day)
