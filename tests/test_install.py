"""Exercise the installer with disposable project, raw target and user profiles."""

import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


INSTALL = Path(__file__).resolve().parents[1] / "install.py"
CREATE = "poteto-skill-creator"
REFACTOR = "poteto-skill-refactor"
USER_RULES = ("--user", "--host", "codex", "antigravity", "--with-rules")


def snapshot(root):
    return {
        path.relative_to(root): path.read_bytes() if path.is_file() else None
        for path in root.rglob("*")
    }


class InstallerTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.sandbox = Path(tmp.name)
        self.home = self.sandbox / "isolated-home"
        self.codex_home = self.home / ".codex-isolated"
        self.codex_rules = self.codex_home / "AGENTS.md"
        self.agy_rules = self.home / ".gemini" / "AGENTS.md"
        self.project = self.sandbox / "试用 project"
        self.project.mkdir()
        self.shared = self.project / ".agents" / "skills"

    def install(self, *options, success=True):
        profile = str(self.home)
        proc = subprocess.run(
            [sys.executable, "-B", str(INSTALL), *map(str, options)],
            cwd=self.sandbox,
            env=dict(os.environ, HOME=profile, USERPROFILE=profile, CODEX_HOME=str(self.codex_home),
                     PYTHONUTF8="1"),
            capture_output=True, encoding="utf-8", timeout=20,
        )
        output = proc.stdout + proc.stderr
        self.assertNotIn("Traceback", output)
        self.assertEqual(proc.returncode == 0, success, output)
        return output

    def assert_pair(self, root):
        for skill in (CREATE, REFACTOR):
            self.assertTrue((root / skill / "SKILL.md").is_file(), root / skill)
        self.assertTrue((root / CREATE / "scripts/poteto.py").is_file())
        self.assertTrue((root / CREATE / "references/design.md").is_file())

    def test_preview_and_missing_check_create_nothing(self):
        opts = ("--project", self.project, "--host", "codex", "antigravity", "--with-rules")
        original = snapshot(self.sandbox)
        self.install(*opts)
        self.assertEqual(snapshot(self.sandbox), original)
        self.install(*opts, "--check", success=False)
        self.assertEqual(snapshot(self.sandbox), original)

    def test_default_shared_respects_opt_in_for_rules(self):
        opts = ("--project", self.project)
        self.install(*opts, "--apply")
        self.assert_pair(self.shared)
        self.assertFalse((self.project / "AGENTS.md").exists())
        self.install(*opts, "--check")

    def test_shared_rules_preserve_text_and_do_not_duplicate(self):
        rule_file = self.project / "AGENTS.md"
        existing = "# 团队规则\r\n请保留这段文字。".encode("utf-8")
        rule_file.write_bytes(existing)
        opts = ("--project", self.project, "--host", "codex", "antigravity", "--with-rules")
        self.install(*opts, "--apply")
        self.assert_pair(self.shared)
        combined = rule_file.read_bytes()
        self.assertTrue(combined.startswith(existing))
        self.assertIn(REFACTOR, combined.decode("utf-8"))
        self.assertEqual(list(self.project.rglob("AGENTS.md")), [rule_file])
        baseline = snapshot(self.project)
        self.install(*opts, "--apply")
        self.install(*opts, "--check")
        self.assertEqual(snapshot(self.project), baseline)
        # Two hosts sharing a rules file must not emit the same block twice.
        other = self.sandbox / "single-host"
        other.mkdir()
        (other / "AGENTS.md").write_bytes(existing)
        self.install("--project", other, "--host", "codex", "--with-rules", "--apply")
        self.assertEqual((other / "AGENTS.md").read_bytes(), combined)

    def test_host_metadata_only_restricts_refactoring(self):
        opts = ("--project", self.project, "--host", "claude", "cursor")
        self.install(*opts, "--apply")
        self.install(*opts, "--check")
        for host in (".claude", ".cursor"):
            root = self.project / host / "skills"
            self.assert_pair(root)
            for skill in (CREATE, REFACTOR):
                text = (root / skill / "SKILL.md").read_text(encoding="utf-8")
                header = text.split("---", 2)[1]
                flag = re.findall(r"(?m)^disable-model-invocation:[ \t]+true[ \t]*$", header)
                self.assertEqual(len(flag), int(skill == REFACTOR), (host, skill))

    def test_raw_target_no_host_wrapping_or_rules(self):
        dest = self.project / "raw"
        opts = ("--target", dest)
        self.install(*opts, "--with-rules", "--apply", success=False)
        self.assertEqual(snapshot(self.project), {})
        self.install(*opts, "--apply")
        self.assert_pair(dest)
        self.install(*opts, "--check")
        self.assertFalse(list(self.project.rglob("AGENTS.md")))

    def test_later_directory_collision_blocks_all_writes(self):
        occupied = self.project / ".cursor" / "skills" / REFACTOR
        occupied.mkdir(parents=True)
        (occupied / "notes.md").write_text("Do not merge", encoding="utf-8")
        before = snapshot(self.sandbox)
        self.install("--project", self.project, "--host", "claude", "cursor", "--apply",
                     success=False)
        self.assertEqual(snapshot(self.sandbox), before)

    def test_local_edits_block_check_and_apply_even_with_other_host_pending(self):
        opts = ("--project", self.project, "--host", "codex")
        self.install(*opts, "--apply")
        local = self.shared / REFACTOR / "SKILL.md"
        local.write_bytes(local.read_bytes() + b"\nMy local change.\n")
        before = snapshot(self.sandbox)
        self.install(*opts, "--check", success=False)
        self.assertEqual(snapshot(self.sandbox), before)
        self.install("--project", self.project, "--host", "claude", "codex", "--with-rules",
                     "--apply", success=False)
        self.assertEqual(snapshot(self.sandbox), before)

    def test_legacy_route_requires_migration_before_writes(self):
        rule = self.project / "AGENTS.md"
        rule.write_bytes(b"<!-- skill-kiln:begin -->\nOld rule\n<!-- skill-kiln:end -->\n")
        before = snapshot(self.sandbox)
        log = self.install("--project", self.project, "--host", "codex", "--with-rules", "--apply", success=False)
        self.assertIn("migration", log)
        self.assertEqual(before, snapshot(self.sandbox))

    def test_user_shared_skills_and_independent_rules(self):
        self.codex_rules.parent.mkdir(parents=True)
        self.agy_rules.parent.mkdir(parents=True)
        codex_text = "# Codex 本地偏好\r\nKeep this.\r\n".encode("utf-8-sig")
        agy_text = "# Antigravity 偏好\nAnother instruction.".encode("utf-8")
        self.codex_rules.write_bytes(codex_text)
        self.agy_rules.write_bytes(agy_text)
        original = snapshot(self.sandbox)
        self.install(*USER_RULES)
        self.assertEqual(snapshot(self.sandbox), original)
        self.install(*USER_RULES, "--apply")
        self.assert_pair(self.home / ".agents" / "skills")
        self.assertFalse((self.home / ".codex").exists())
        for path, own, other in ((self.codex_rules, codex_text, agy_text),
                                 (self.agy_rules, agy_text, codex_text)):
            content = path.read_bytes()
            self.assertTrue(content.startswith(own))
            self.assertNotIn(other.decode("utf-8-sig"), content.decode("utf-8-sig"))
            self.assertIn(REFACTOR.encode(), content)
        installed = snapshot(self.sandbox)
        self.install(*USER_RULES, "--check")
        self.install(*USER_RULES, "--apply")
        self.assertEqual(snapshot(self.sandbox), installed)

    def test_user_late_rule_conflict_leaves_both_files_and_skills_untouched(self):
        self.codex_rules.parent.mkdir(parents=True)
        self.agy_rules.parent.mkdir(parents=True)
        self.codex_rules.write_bytes(b"# My Codex settings\n")
        self.agy_rules.write_bytes(b"<!-- poteto-skill-creator:begin -->\npartial block\n")
        before = snapshot(self.sandbox)
        self.install(*USER_RULES, "--apply", success=False)
        self.assertEqual(snapshot(self.sandbox), before)

    def test_user_codex_override_refuses_rule_append_but_allows_skills_only(self):
        self.codex_home.mkdir(parents=True)
        override = self.codex_home / "AGENTS.override.md"
        override.write_bytes(b"# Priority instructions\n")
        before = snapshot(self.sandbox)
        self.install(*USER_RULES, "--apply", success=False)
        self.assertEqual(snapshot(self.sandbox), before)
        self.install("--user", "--host", "codex", "antigravity", "--apply")
        self.assert_pair(self.home / ".agents" / "skills")
        self.assertEqual(override.read_bytes(), b"# Priority instructions\n")
        self.assertFalse(self.codex_rules.exists())
        self.assertFalse(self.agy_rules.exists())


if __name__ == "__main__":
    unittest.main()
