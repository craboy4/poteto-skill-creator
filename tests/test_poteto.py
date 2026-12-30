"""Black-box tests for the dependency-free CLI. No access to installed skills."""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


CLI = Path(__file__).resolve().parents[1] / "skills/poteto-skill-creator/scripts/poteto.py"


class PotetoTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "测试 skills"
        self.skill = self.root / "sample-skill"
        self.entry = self.skill / "SKILL.md"

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(CLI), *map(str, args), "--json"],
            capture_output=True, encoding="utf-8", timeout=15,
        )

    def expect(self, status, *args):
        proc = self.run_cli(*args)
        self.assertEqual(proc.returncode, status, (proc.stdout, proc.stderr))
        self.assertEqual(proc.stderr, "")
        result = json.loads(proc.stdout)
        self.assertEqual(result["ok"], status == 0)
        self.assertEqual(bool(result["errors"]), status != 0)
        return result

    def skill_file(self, body="Do the task.", description="Test a request.", name="sample-skill"):
        self.skill.mkdir(exist_ok=True, parents=True)
        self.entry.write_text(
            f"---\nname: {name}\ndescription: {description}\n---\n{body}\n",
            encoding="utf-8",
        )

    def test_route_selection_never_writes(self):
        command = ("guard", self.skill, "--intent")
        self.assertEqual(self.expect(0, *command, "create")["action"], "create")
        for intent in ("audit", "refactor", "use", "edit"):
            self.expect(1, *command, intent, "--explicit")
        self.assertFalse(self.root.exists())
        self.skill_file()
        before = self.entry.read_bytes()
        self.expect(1, *command, "create", "--explicit")
        for intent in ("use", "edit"):
            self.assertEqual(self.expect(0, *command, intent)["action"], "passthrough")
        for intent in ("audit", "refactor"):
            self.expect(1, *command, intent)
            self.assertEqual(self.expect(0, *command, intent, "--explicit")["action"], intent)
        self.assertEqual(self.entry.read_bytes(), before)
        self.assertEqual(list(self.skill.iterdir()), [self.entry])

    def test_ambiguous_targets(self):
        self.skill.mkdir(parents=True)
        self.expect(1, "guard", self.skill, "--intent", "audit", "--explicit")
        self.expect(1, "new", self.skill.name, "--root", self.root)
        self.assertFalse(self.entry.exists())
        self.entry.write_text("user content", encoding="utf-8")
        self.expect(1, "guard", self.entry, "--intent", "refactor", "--explicit")
        self.expect(1, "new", self.skill.name, "--root", self.root)
        self.assertEqual(self.entry.read_text(encoding="utf-8"), "user content")

    def test_dangling_symlink_is_occupied(self):
        self.root.mkdir()
        missing = self.root / "missing"
        try:
            self.skill.symlink_to(missing, target_is_directory=True)
        except (NotImplementedError, PermissionError):
            self.skipTest("symlinks unavailable on this host")
        except OSError as exc:
            if getattr(exc, "winerror", None) != 1314:
                raise
            self.skipTest("Windows symlink privilege unavailable")
        self.expect(1, "guard", self.skill, "--intent", "create")
        self.expect(1, "new", self.skill.name, "--root", self.root)
        self.assertTrue(self.skill.is_symlink())
        self.assertFalse(missing.exists())

    def test_new_competing_writers(self):
        with ThreadPoolExecutor(max_workers=4) as pool:
            jobs = [pool.submit(self.run_cli, "new", self.skill.name, "--root", self.root)
                    for _ in range(4)]
        self.assertEqual(sorted(job.result().returncode for job in jobs), [0, 1, 1, 1])
        before = self.entry.read_bytes()
        draft = self.expect(1, "check", self.skill)
        self.assertTrue(any("POTETO_DRAFT" in error for error in draft["errors"]))
        self.assertEqual(before, self.entry.read_bytes())
        self.skill_file()
        self.expect(0, "check", self.skill)

    def test_invalid_or_nonportable_names_fail_before_writes(self):
        for name in ("a--b", "CamelCase", "quote'", "../escape", "a" * 65, "com1", "nul", "a-"):
            with self.subTest(name=name):
                self.expect(1, "new", name, "--root", self.root)
        self.assertFalse(self.root.exists())

    def test_legal_name_that_looks_like_yaml_boolean(self):
        self.expect(0, "new", "true", "--root", self.root)
        draft = self.expect(1, "check", self.root / "true")
        self.assertTrue(all("POTETO_DRAFT" in error for error in draft["errors"]))

    def test_legacy_scaffold_still_fails(self):
        self.skill_file(body="KILN_DRAFT")
        self.assertIn("KILN_DRAFT", self.expect(1, "check", self.skill)["errors"][0])

    def test_frontmatter_errors_have_file_and_fix(self):
        for changes in (
            {"name": "another"}, {"description": "    "}, {"description": "null"},
            {"description": "a" * 1025}, {"description": "bad: YAML"},
            {"description": "ok\nname: sample-skill"}, {"description": '"unfinished'},
            {"body": "  "},
        ):
            with self.subTest(changes=changes):
                self.skill_file(**changes)
                errors = self.expect(1, "check", self.skill)["errors"]
                self.assertIn("SKILL.md:", errors[0])

    def test_bom_crlf_blocks_and_metadata(self):
        for desc in (
            '"Use to explain: examples #1 and #2" # note',
            "'Don''t skip these: quoted examples.'",
            ">-\n  合并多行说明。\n  当需要整理报告时使用。",
            "|\n  Use when editing:\n  * a file",
        ):
            with self.subTest(desc=desc):
                self.skill_file(description=desc + "\nmetadata:\n  name: Example")
                self.entry.write_bytes(self.entry.read_text(encoding="utf-8")
                                       .replace("\n", "\r\n").encode("utf-8-sig"))
                self.expect(0, "check", self.skill)

    def test_local_links_and_scoped_exclusions(self):
        self.skill_file(
            "[asset](assets/one%20two.png?small#note)\n"
            "[guide](<assets/one two.png> \"title\")\n"
            "[peer](../other/SKILL.md)\n"
            "[remote](https://example.invalid/unknown) [top](#top)\n"
            "`[sample](example.md)`\n~~~md\n[example](absent.md)\n~~~\n"
            "[out](../../outside)\n"
        )
        before = self.entry.read_bytes()
        result = self.expect(1, "check", self.skill)
        self.assertEqual(len(result["errors"]), 3)
        self.assertIn("SKILL.md:5", result["errors"][0])
        self.assertEqual(len(result["warnings"]), 1)
        (self.skill / "assets").mkdir()
        (self.skill / "assets/one two.png").touch()
        (self.root / "other").mkdir()
        (self.root / "other/SKILL.md").touch()
        self.expect(0, "check", self.skill)
        self.assertEqual(self.entry.read_bytes(), before)

    def test_no_frontmatter_or_invalid_encoding(self):
        self.skill.mkdir(parents=True)
        for bad in (b"", b"---\nname: sample-skill", b"\xff\xfe", b"# plain"):
            self.entry.write_bytes(bad)
            self.expect(1, "check", self.skill)


if __name__ == "__main__":
    unittest.main()
