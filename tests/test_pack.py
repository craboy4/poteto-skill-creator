"""Exercise the release command in disposable directories."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
CHAT = "poteto-skill-creator-chat.md"


class PackTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def pack(self, dest, success=True):
        proc = subprocess.run(
            [sys.executable, "-B", str(ROOT / "pack.py"), "--out", str(dest)],
            cwd=self.root, capture_output=True, timeout=15, encoding="utf-8",
            env=dict(os.environ, PYTHONUTF8="1"),
        )
        self.assertNotIn("Traceback", proc.stderr)
        self.assertEqual(proc.returncode, 0 if success else 1, proc.stderr)

    def test_portable_outputs(self):
        first, second = self.root / "发布 artifacts", self.root / "second"
        for dest in (first, first, second):
            self.pack(dest)
        self.assertEqual({p.name for p in first.iterdir()},
                         {CHAT, "poteto-skill-creator.zip", "poteto-skill-refactor.zip"})
        for file in first.iterdir():
            self.assertEqual(file.read_bytes(), (second / file.name).read_bytes())
        for file in first.glob("*.zip"):
            with ZipFile(file) as archive:
                self.assertIsNone(archive.testzip())
                self.assertIn(file.stem + "/SKILL.md", archive.namelist())
                for name in archive.namelist():
                    self.assertTrue(name.startswith(file.stem + "/"))
                    self.assertNotIn("__pycache__", name)
                    self.assertFalse(name.endswith(".pyc"))
                    self.assertNotIn("..", Path(name).parts)
        text = (first / CHAT).read_text(encoding="utf-8")
        guide = ROOT / "skills/poteto-skill-creator/references/design.md"
        self.assertIn(guide.read_text(encoding="utf-8").strip(), text)
        self.assertIn("只给建议", text)
        self.assertIn("read-only", text)
        self.assertNotIn("poteto.py", text)
        self.assertNotIn("references/design.md", text)

    def test_conflict_protects_existing_output(self):
        existing = self.root / CHAT
        existing.write_bytes(b"custom")
        self.pack(self.root, success=False)
        self.assertEqual(existing.read_bytes(), b"custom")
        self.assertFalse(list(self.root.glob("*.zip")))
