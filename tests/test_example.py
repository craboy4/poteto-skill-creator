"""Check what the next command in the pipeline receives."""

import json
from pathlib import Path
import subprocess
import sys
import unittest


EXPORT = Path(__file__).resolve().parents[1] / "examples/headline-demo/headline.py"


class HeadlineTests(unittest.TestCase):
    def export(self, title):
        return subprocess.run(
            [sys.executable, "-B", str(EXPORT), title],
            capture_output=True, encoding="utf-8", timeout=10,
        )

    def test_exact_fit_keeps_original(self):
        for title in ("How honeybees cool their hives", "蜂" * 29 + "？"):
            with self.subTest(title=title):
                result = self.export(title)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout), {"headline": title})
                self.assertEqual(result.stderr, "")

    def test_rejection_emits_no_record(self):
        for title in ("How honey bees cool their hives", "How honeybees cool a crowded hive",
                      "蜂" * 30 + "？", "  ", "two\nlines", "end\n"):
            with self.subTest(title=title):
                result = self.export(title)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
                self.assertTrue(result.stderr)
