import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import vault


class Commands(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve() / "My notes"

    def invoke(self, *args):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = vault.main(list(args))
        return status, out.getvalue(), err.getvalue()

    def snapshot(self):
        return {
            p.relative_to(self.root): (p.stat().st_mtime_ns, p.read_bytes())
            for p in self.root.rglob("*")
            if p.is_file()
        }

    def test_preview_and_retry(self):
        self.assertEqual(self.invoke("init", str(self.root), "--dry-run")[0], 0)
        self.assertFalse(self.root.exists())
        self.assertEqual(self.invoke("init", str(self.root))[0], 0)
        before = self.snapshot()
        self.assertEqual(len(before), 5)
        self.assertEqual(self.invoke("init", str(self.root))[0], 2)
        status, out, _ = self.invoke("audit", str(self.root), "--json")
        self.assertEqual(status, 0)
        result = json.loads(out)
        self.assertEqual(result["profile"], "both")
        self.assertEqual(result["workflow"]["missing_daily"], [])
        self.assertEqual(before, self.snapshot())

    def test_existing_folder(self):
        self.root.mkdir()
        self.assertEqual(self.invoke("init", str(self.root))[0], 2)
        note = self.root / "HOME.md"
        note.write_text("keep")
        self.assertEqual(self.invoke("init", str(self.root))[0], 2)
        self.assertEqual(note.read_text(), "keep")

    def test_interruption(self):
        real = Path.open

        def fail(path, *args, **kwargs):
            if path.name == "NEXT_ACTIONS.md":
                raise OSError
            return real(path, *args, **kwargs)

        with patch.object(Path, "open", fail):
            self.assertEqual(self.invoke("init", str(self.root))[0], 2)
        self.assertFalse(self.root.exists())
        self.assertEqual(self.invoke("init", str(self.root))[0], 0)

    def test_link_resolution_and_privacy(self):
        self.root.mkdir()
        for folder in ["one", "two", ".hidden"]:
            p = self.root / folder
            p.mkdir()
            (p / "Note.md").write_text("hello")
        (self.root / "Private.md").write_text(
            "[[Note]] [[one/Note#Section|alias]] [[Missing]] [[#Here]]\n"
            "`[[inline]]`\n```md\n[[example]]\n```\n"
        )
        (self.root / "Blank.md").write_text(" ")
        status, out, _ = self.invoke("audit", str(self.root), "--json")
        self.assertEqual(status, 1)
        self.assertNotIn("Private", out)
        self.assertNotIn("Missing", out)
        self.assertEqual(
            json.loads(out)["markdown"],
            {
                "notes": 4,
                "unresolved": 1,
                "ambiguous": 1,
                "empty": 1,
                "skipped_entries": 1,
            },
        )
        self.assertIn("Private", self.invoke("audit", str(self.root), "--details")[1])

    def test_missing_layout_and_corrupt_marker(self):
        self.root.mkdir()
        self.assertEqual(self.invoke("audit", str(self.root))[0], 2)
        (self.root / "Book.md").write_text("hello")
        self.assertEqual(self.invoke("audit", str(self.root))[0], 0)
        (self.root / vault.MARKER).write_text('{"version":1,"created":"private-data"}')
        status, out, err = self.invoke("audit", str(self.root))
        self.assertEqual(status, 2)
        self.assertNotIn("private-data", out + err)

    def test_linked_destination(self):
        dest = self.root.parent / "linked"
        dest.symlink_to(self.root)
        self.assertEqual(self.invoke("init", str(dest))[0], 2)
        self.assertFalse(self.root.exists())

    def test_no_fabricated_tasks(self):
        self.invoke("init", str(self.root))
        (self.root / vault.QUEUE).write_text("# Tasks\n\n## Me\n")
        status, out, _ = self.invoke("audit", str(self.root), "--json")
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(out)["workflow"]["open"], 0)

    def test_ignore_examples(self):
        self.assertEqual(list(vault.links("``[[fiction]]`` [[real]]")), ["real"])

    def test_cli_profile(self):
        self.invoke("init", str(self.root))
        self.assertIn("Profile  both", self.invoke("audit", str(self.root))[1])
