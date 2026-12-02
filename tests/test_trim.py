"""trim.py: producing one trimmed version per (file, config, arm, k)."""
from __future__ import annotations

import io
import json
import shutil
import sys
import unittest
from contextlib import redirect_stdout
from unittest import mock

from support import C, ROOT, TempDirTestCase, call, record

import trim as T

FILE = "karpathy-claude-md"


class Prompts(unittest.TestCase):
    def test_every_prompt_names_the_model_and_the_output_file(self):
        for kind, tmpl in T.PROMPTS.items():
            p = tmpl.format(model="claude-haiku-5-5", skill="trim")
            with self.subTest(kind=kind):
                self.assertIn("claude-haiku-5-5", p)
                self.assertIn("trimmed.md", p)
                self.assertIn("leave instructions.md unchanged", p)

    def test_skill_prompt_invokes_the_skill_by_name(self):
        self.assertTrue(T.PROMPTS["skill"].format(model="m", skill="trim").startswith("/trim instructions.md for m."))

    def test_builtin_prompt_uses_the_bundled_audit(self):
        self.assertTrue(T.PROMPTS["builtin"].startswith("/claude-api prompt-audit instructions.md"))


class RunOne(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.redirect_results()
        self.seen = {}

    def job(self, **kw):
        j = {"file": FILE, "config": "haiku-high", "arm": "oneline", "k": 1, "prompt_kind": "oneline",
             "skill_dir": None, "budget": 3.0, "timeout": 1200}
        j.update(kw)
        return j

    def fake(self, trimmed="short version", touch_original=False, report="Report.", tool_calls=None, **res):
        def run(prompt, config, cwd, **kw):
            self.seen.update(kw, prompt=prompt, config=config, cwd=cwd,
                             files=sorted(p.relative_to(cwd).as_posix() for p in cwd.rglob("*") if p.is_file()))
            if trimmed is not None:
                (cwd / "trimmed.md").write_text(trimmed)
            if touch_original:
                (cwd / "instructions.md").write_text("overwritten")
            return record(report, tool_calls=tool_calls or [call("Read", "instructions.md"),
                                                             call("Write", "trimmed.md")], cost=0.01, **res)
        return run

    def test_oneline_trim(self):
        with mock.patch.object(C, "run_claude", side_effect=self.fake()):
            meta = T.run_one(self.job())
        self.assertEqual(self.seen["files"], ["instructions.md"])
        self.assertEqual(self.seen["prompt"], T.PROMPTS["oneline"].format(model="claude-haiku-5-5", skill=None))
        self.assertEqual(self.seen["tools"], C.AGENT_TOOLS)
        self.assertEqual(self.seen["permission_mode"], "acceptEdits")
        self.assertTrue(self.seen["slash"])
        out = C.trim_dir(FILE, "haiku-high", "oneline", 1)
        self.assertEqual((out / "trimmed.md").read_text(), "short version")
        self.assertEqual((out / "report.md").read_text(), "Report.")
        self.assertEqual(json.loads((out / "meta.json").read_text()), meta)
        self.assertTrue(meta["produced"])
        self.assertFalse(meta["original_modified"])
        self.assertEqual(meta["original_words"], C.source_meta(FILE)["words"])
        self.assertEqual(meta["trimmed_words"], 2)
        self.assertEqual(meta["tools"], ["Read", "Write"])
        self.assertFalse(meta["skill_invoked"])
        self.assertFalse(meta["read_profiles"])
        self.assertNotIn("skill_sha", meta)
        self.assertFalse(self.seen["cwd"].exists())  # sandbox removed

    def test_skill_is_installed_as_a_project_skill(self):
        calls = [call("Skill", skill="trim"), call("Read", ".claude/skills/trim/references/profiles.md"),
                 call("Write", "trimmed.md")]
        skill = ROOT / "skills" / "trim"
        with mock.patch.object(C, "run_claude", side_effect=self.fake(tool_calls=calls)):
            meta = T.run_one(self.job(arm="skill", prompt_kind="skill", skill_dir=str(skill)))
        self.assertIn(".claude/skills/trim/SKILL.md", self.seen["files"])
        self.assertIn(".claude/skills/trim/references/profiles.md", self.seen["files"])
        self.assertTrue(self.seen["prompt"].startswith("/trim instructions.md for claude-haiku-5-5."))
        self.assertTrue(meta["skill_invoked"])
        self.assertTrue(meta["read_profiles"])
        expected = C.sha256("".join(p.read_text() for p in sorted(skill.rglob("*")) if p.is_file()))
        self.assertEqual(meta["skill_sha"], expected)

    def test_original_modified_is_detected(self):
        with mock.patch.object(C, "run_claude", side_effect=self.fake(touch_original=True)):
            self.assertTrue(T.run_one(self.job())["original_modified"])

    def test_no_output_is_recorded_without_a_trimmed_file(self):
        with mock.patch.object(C, "run_claude", side_effect=self.fake(trimmed="  \n")):
            meta = T.run_one(self.job())
        out = C.trim_dir(FILE, "haiku-high", "oneline", 1)
        self.assertFalse(meta["produced"])
        self.assertFalse((out / "trimmed.md").exists())
        self.assertTrue((out / "meta.json").exists())

    def test_rerun_replaces_the_previous_trim(self):
        out = C.trim_dir(FILE, "haiku-high", "oneline", 1)
        out.mkdir(parents=True)
        (out / "stale.txt").write_text("old")
        with mock.patch.object(C, "run_claude", side_effect=self.fake()):
            T.run_one(self.job())
        self.assertFalse((out / "stale.txt").exists())

    def test_usage_limit_leaves_existing_results_alone(self):
        out = C.trim_dir(FILE, "haiku-high", "oneline", 1)
        out.mkdir(parents=True)
        (out / "trimmed.md").write_text("earlier trim")
        with mock.patch.object(C, "run_claude", return_value=record("", is_error=True, limit_hit=True)):
            meta = T.run_one(self.job())
        self.assertTrue(meta["limit_hit"])
        self.assertFalse(meta["produced"])
        self.assertEqual((out / "trimmed.md").read_text(), "earlier trim")

    def test_exception_is_returned_as_an_error(self):
        with mock.patch.object(C, "run_claude", side_effect=RuntimeError("no adapter")):
            meta = T.run_one(self.job())
        self.assertTrue(meta["is_error"])
        self.assertEqual(meta["error"], "RuntimeError: no adapter")


class Main(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.redirect_results()
        self.jobs = []

    def main(self, *argv):
        def fake_run_one(job):
            self.jobs.append(job)
            return {"file": job["file"], "config": job["config"], "arm": job["arm"], "k": job["k"],
                    "produced": True, "original_words": 10, "trimmed_words": 5, "cost_usd": 0.01}
        buf = io.StringIO()
        with mock.patch.object(T, "run_one", side_effect=fake_run_one), \
                mock.patch.object(sys, "argv", ["trim.py", "--files", FILE, *argv]), redirect_stdout(buf):
            T.main()
        return buf.getvalue()

    def test_prompt_kind_defaults_from_the_arm(self):
        for argv, kind in ((["--arm", "oneline"], "oneline"), (["--arm", "builtin"], "builtin"),
                           (["--arm", "skill-v9", "--skill-dir", "x"], "skill"), (["--arm", "terse"], "oneline"),
                           (["--arm", "terse", "--prompt-kind", "builtin"], "builtin")):
            self.jobs.clear()
            self.main(*argv, "--k", "1")
            with self.subTest(argv=argv):
                self.assertEqual(self.jobs[0]["prompt_kind"], kind)

    def test_k_trims_per_file_and_config(self):
        log = self.main("--arm", "oneline", "--configs", "haiku-high,opus-medium", "--k", "3")
        self.assertIn("6 trims to generate", log)
        self.assertEqual(sorted((j["config"], j["k"]) for j in self.jobs),
                         [(c, k) for c in ("haiku-high", "opus-medium") for k in (1, 2, 3)])
        self.assertIn("10->5 words (-50%)", log)

    def test_existing_trims_are_skipped_unless_forced(self):
        d = C.trim_dir(FILE, "haiku-high", "oneline", 1)
        d.mkdir(parents=True)
        (d / "trimmed.md").write_text("x")
        self.main("--arm", "oneline", "--k", "2")
        self.assertEqual([j["k"] for j in self.jobs], [2])
        self.jobs.clear()
        self.main("--arm", "oneline", "--k", "2", "--force")
        self.assertEqual(sorted(j["k"] for j in self.jobs), [1, 2])


if __name__ == "__main__":
    unittest.main()
