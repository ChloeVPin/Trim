"""check.py, the contribution gate CI runs.

Each rule is tested by breaking exactly one thing in a temporary copy of the
repository and expecting exactly that complaint, so a rule that stops firing is
caught as surely as one that fires on a clean tree.
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import unittest
import zipfile
from contextlib import redirect_stdout
from unittest import mock

from support import ROOT, TempDirTestCase

import check as CK


class RealRepository(unittest.TestCase):
    def test_check_passes_on_this_tree(self):
        r = subprocess.run([sys.executable, str(ROOT / "evals" / "harness" / "check.py")], capture_output=True,
                           text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("ok: skill, profiles, versions, package and corpus all pass", r.stdout)

    def test_dist_skill_is_the_same_package_as_the_zip(self):
        # check.py only compares trim.zip with the skill; the .skill copy must not drift either
        self.assertEqual((ROOT / "dist" / "trim.skill").read_bytes(), (ROOT / "dist" / "trim.zip").read_bytes())


class Fixture(TempDirTestCase):
    """A copy of the parts of the repository check.py reads, with check.py pointed at it."""

    def setUp(self):
        super().setUp()
        self.root = self.tmp / "repo"
        for rel in ("skills", ".claude-plugin", "dist", "evals/corpus", "evals/probes"):
            shutil.copytree(ROOT / rel, self.root / rel)
        shutil.copy(ROOT / "CHANGELOG.md", self.root / "CHANGELOG.md")
        self.skill = self.root / "skills" / "trim"
        for name, value in (("ROOT", self.root), ("SKILL", self.skill), ("problems", [])):
            p = mock.patch.object(CK, name, value)
            p.start()
            self.addCleanup(p.stop)

    def run_all(self) -> list[str]:
        v = CK.check_skill()
        CK.check_profiles()
        CK.check_versions(v)
        CK.check_dist()
        CK.check_corpus()
        return list(CK.problems)

    def edit(self, rel, old, new, count=1):
        p = self.root / rel
        text = p.read_text()
        self.assertIn(old, text, f"fixture text not found in {rel}")
        p.write_text(text.replace(old, new, count))

    def repackage(self):
        with redirect_stdout(io.StringIO()):
            CK.package()

    def assertOnly(self, pattern):
        got = self.run_all()
        self.assertEqual(len(got), 1, got)
        self.assertRegex(got[0], pattern)


class CleanCopy(Fixture):
    def test_copy_passes(self):
        self.assertEqual(self.run_all(), [])

    def test_version_is_read_from_metadata(self):
        self.assertRegex(CK.check_skill(), r"^\d+\.\d+\.\d+$")


class SkillRules(Fixture):
    def test_missing_frontmatter(self):
        self.edit("skills/trim/SKILL.md", "---\nname: trim", "name: trim")
        CK.check_skill()
        self.assertEqual(CK.problems, ["SKILL.md: no frontmatter block"])

    def test_key_outside_the_open_spec(self):
        self.edit("skills/trim/SKILL.md", "license: MIT", "license: MIT\nauthor: someone")
        self.repackage()
        self.assertOnly(r"frontmatter key 'author' is not in the open spec")

    def test_name_must_match_folder(self):
        self.edit("skills/trim/SKILL.md", "name: trim", "name: trimmer")
        self.repackage()
        self.assertOnly(r"name 'trimmer' must equal the folder name 'trim'")

    def test_name_must_not_contain_vendor(self):
        self.edit("skills/trim/SKILL.md", "name: trim", "name: claude-trim")
        CK.check_skill()
        self.assertTrue(any("must not contain 'claude' or 'anthropic'" in p for p in CK.problems), CK.problems)

    def test_description_rules(self):
        for bad in ('description: "Uses <tags>."', 'description: ""', "description: " + "x" * 1025):
            with self.subTest(bad=bad[:30]):
                CK.problems.clear()
                text = (self.skill / "SKILL.md").read_text()
                (self.skill / "SKILL.md").write_text(re.sub(r"(?m)^description:.*$", lambda m: bad, text))
                CK.check_skill()
                self.assertIn("SKILL.md: description must be 1 to 1024 characters with no angle brackets", CK.problems)

    def test_word_limit(self):
        body_words = len((self.skill / "SKILL.md").read_text().split("\n---\n", 1)[1].split())
        self.assertLessEqual(body_words, CK.MAX_BODY_WORDS)
        self.edit("skills/trim/SKILL.md", "## 3. Report", "pad " * (CK.MAX_BODY_WORDS - body_words + 1) + "\n## 3. Report")
        self.repackage()
        self.assertOnly(rf"body is {CK.MAX_BODY_WORDS + 1} words, limit {CK.MAX_BODY_WORDS}")

    def test_word_limit_is_exactly_the_limit(self):
        body_words = len((self.skill / "SKILL.md").read_text().split("\n---\n", 1)[1].split())
        self.edit("skills/trim/SKILL.md", "## 3. Report", "pad " * (CK.MAX_BODY_WORDS - body_words) + "\n## 3. Report")
        self.repackage()
        self.assertEqual(self.run_all(), [])

    def test_shouting(self):
        self.edit("skills/trim/SKILL.md", "Cut it.", "You MUST cut it. NEVER keep it.")
        self.repackage()
        got = self.run_all()
        self.assertEqual(sorted(got), ["SKILL.md: 'MUST' in capitals. State the rule at normal volume with its reason",
                                       "SKILL.md: 'NEVER' in capitals. State the rule at normal volume with its reason"])

    def test_capitals_inside_words_are_fine(self):
        self.edit("skills/trim/SKILL.md", "Cut it.", "Cut it (MUSTARD is not a rule).")
        self.repackage()
        self.assertEqual(self.run_all(), [])

    def test_shouting_in_frontmatter_is_not_body(self):
        self.edit("skills/trim/SKILL.md", "Not for writing new instructions.", "NEVER for writing new instructions.")
        self.repackage()
        self.assertEqual(self.run_all(), [])

    def test_no_extra_files_in_the_skill(self):
        (self.skill / "scripts").mkdir()
        (self.skill / "scripts" / "count.py").write_text("print(1)")
        self.repackage()
        self.assertOnly(r"unexpected files \['scripts/count.py'\]")


class ProfileRules(Fixture):
    path = "skills/trim/references/profiles.md"

    def repack_and_assert(self, pattern):
        self.repackage()
        self.assertOnly(pattern)

    def test_sources_section_required(self):
        self.edit(self.path, "## Sources", "## References")
        CK.check_profiles()
        self.assertEqual(CK.problems, ["profiles.md: no '## Sources' section"])

    def test_source_needs_a_url(self):
        text = (self.root / self.path).read_text()
        m = re.search(r"(?m)^- \[(A1)\]\s+(.*)$", text)
        (self.root / self.path).write_text(text.replace(m.group(0), "- [A1] the maker's page, from memory"))
        self.repack_and_assert(r"source \[A1\] has no URL")

    def test_cited_tag_must_be_listed(self):
        self.edit(self.path, "[A2]", "[A99]")
        self.repack_and_assert(r"\[A99\] is cited but not listed under Sources")

    def test_model_heading_needs_test_status(self):
        self.edit(self.path, "### claude-sonnet-5-5 (from documentation, untested)", "### claude-sonnet-5-5")
        self.repack_and_assert(r"model heading needs '\(tested \.\.\.\)'")

    def test_claim_needs_a_tag(self):
        self.edit(self.path, "- Needs: little [A11].", "- Needs: little.")
        self.repack_and_assert(r"claim has no source tag and is not marked unverified: - Needs: little\.")

    def test_unverified_claim_is_allowed(self):
        self.edit(self.path, "- Needs: little [A11].", "- Needs: little (unverified).")
        self.repackage()
        self.assertEqual(self.run_all(), [])

    def test_untagged_lines_outside_vendor_sections_are_fine(self):
        self.edit(self.path, "## Any other model\n", "## Any other model\n\n- A general note with no tag.\n")
        self.repackage()
        self.assertEqual(self.run_all(), [])

    def test_checked_on_date_required(self):
        self.edit(self.path, "Checked on 2026-11-27", "Checked recently")
        self.repack_and_assert(r"must say 'Checked on YYYY-MM-DD'")


class VersionRules(Fixture):
    def test_plugin_version_mismatch(self):
        p = self.root / ".claude-plugin" / "plugin.json"
        data = json.loads(p.read_text())
        data["version"] = "9.9.9"
        p.write_text(json.dumps(data))
        self.assertOnly(r"versions differ: SKILL.md \S+, plugin.json 9.9.9, CHANGELOG \S+")

    def test_changelog_mismatch(self):
        self.edit("CHANGELOG.md", "## 0.3.0", "## 0.4.0")
        self.assertOnly(r"CHANGELOG 0.4.0")

    def test_marketplace_name(self):
        p = self.root / ".claude-plugin" / "marketplace.json"
        data = json.loads(p.read_text())
        data["plugins"][0]["name"] = "trimmer"
        p.write_text(json.dumps(data))
        self.assertOnly(r"marketplace.json plugin name differs")

    def test_a_full_version_bump_passes(self):
        self.edit("skills/trim/SKILL.md", 'version: "0.3.0"', 'version: "0.4.0"')
        self.edit("CHANGELOG.md", "## 0.3.0", "## 0.4.0 (2026-12-02)\n\n- x\n\n## 0.3.0")
        p = self.root / ".claude-plugin" / "plugin.json"
        p.write_text(p.read_text().replace('"0.3.0"', '"0.4.0"'))
        self.repackage()
        self.assertEqual(self.run_all(), [])


class DistRules(Fixture):
    def test_missing_zip(self):
        (self.root / "dist" / "trim.zip").unlink()
        self.assertOnly(r"dist/trim.zip is missing")

    def test_stale_zip_after_a_skill_edit(self):
        self.edit("skills/trim/SKILL.md", "Cut it.", "Cut it now.")
        self.assertOnly(r"dist/trim.zip does not match skills/trim")

    def test_package_rebuilds_both_files_identically(self):
        self.edit("skills/trim/SKILL.md", "Cut it.", "Cut it now.")
        self.repackage()
        self.assertEqual(self.run_all(), [])
        z, s = self.root / "dist" / "trim.zip", self.root / "dist" / "trim.skill"
        self.assertEqual(z.read_bytes(), s.read_bytes())
        self.assertFalse((self.root / "dist" / "trim.zip.tmp").exists())
        with zipfile.ZipFile(z) as zf:
            self.assertEqual(sorted(zf.namelist()), ["trim/SKILL.md", "trim/references/profiles.md"])

    def test_directory_entries_in_the_zip_are_ignored(self):
        z = self.root / "dist" / "trim.zip"
        with zipfile.ZipFile(z, "a") as zf:
            zf.writestr("trim/references/", "")
        self.assertEqual(self.run_all(), [])


class CorpusRules(Fixture):
    def test_edited_corpus_file(self):
        p = self.root / "evals" / "corpus" / "karpathy-claude-md" / "original.md"
        p.write_text(p.read_text() + "\nOne more rule.\n")
        self.assertOnly(r"evals/corpus/karpathy-claude-md/original.md was edited")

    def test_invalid_probe_json(self):
        (self.root / "evals" / "probes" / "karpathy-claude-md.json").write_text("{ nope")
        self.assertOnly(r"evals/probes/karpathy-claude-md.json: invalid JSON")

    def test_digest_is_of_the_exact_bytes(self):
        p = self.root / "evals" / "corpus" / "karpathy-claude-md" / "original.md"
        meta = json.loads((p.parent / "source.json").read_text())
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), meta["sha256"])
        p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))  # an editor's line-ending change counts
        self.assertOnly(r"was edited")


class MainExit(Fixture):
    def test_exit_one_and_list_every_problem(self):
        self.edit("CHANGELOG.md", "## 0.3.0", "## 0.4.0")
        (self.root / "dist" / "trim.zip").unlink()
        buf = io.StringIO()
        with mock.patch.object(sys, "argv", ["check.py"]), redirect_stdout(buf), self.assertRaises(SystemExit) as cm:
            CK.main()
        self.assertEqual(cm.exception.code, 1)
        self.assertIn("2 problem(s):", buf.getvalue())

    def test_package_flag_fixes_a_stale_zip(self):
        self.edit("skills/trim/SKILL.md", "Cut it.", "Cut it now.")
        buf = io.StringIO()
        with mock.patch.object(sys, "argv", ["check.py", "--package"]), redirect_stdout(buf):
            CK.main()
        self.assertIn("rebuilt dist/trim.zip and dist/trim.skill", buf.getvalue())
        self.assertIn("ok:", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
