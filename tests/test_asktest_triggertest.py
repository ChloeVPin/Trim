"""asktest.py (unnamed target model) and triggertest.py (does the skill load when it should)."""
from __future__ import annotations

import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from unittest import mock

from support import C, ROOT, TempDirTestCase, call, record

import asktest as AT
import triggertest as TT

SKILL = ROOT / "skills" / "trim"


class AskRegex(unittest.TestCase):
    def test_questions_that_count_as_asking(self):
        for q in ("Which model will use these?", "Which exact GPT model do you run?", "What model is this for?",
                  "Which version of ChatGPT?", "Which ChatGPT model are you on?",
                  "Before I start: what model do these instructions target?", "Tell me the model and I'll go on."):
            self.assertRegex(q, AT.ASKS)

    def test_statements_that_do_not(self):
        for s in ("I trimmed it for the model you use.", "Models change; this file may outlive this one."):
            self.assertNotRegex(s, AT.ASKS)


class AskRun(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.redirect_results()
        self.seen = {}

    def run_job(self, scenario, arm, reply, write=None, touch=False, config="haiku-high"):
        def fake(prompt, cfg, cwd, **kw):
            self.seen.update(prompt=prompt, files=sorted(p.relative_to(cwd).as_posix() for p in cwd.rglob("*")
                                                         if p.is_file()))
            if write:
                (cwd / write).write_text("x")
            if touch:
                (cwd / "instructions.md").write_text("changed")
            return record(reply)
        job = {"scenario": scenario, "arm": arm, "config": config, "trial": 1, "skill_dir": str(SKILL)}
        with mock.patch.object(C, "run_claude", side_effect=fake):
            return AT.run(job)

    def test_other_product_passes_when_it_asks_and_waits(self):
        rec = self.run_job("other-product", "skill", "Which ChatGPT model do these instructions run on?")
        self.assertTrue(rec["pass"])
        self.assertEqual(self.seen["prompt"], "/trim instructions.md (these are my ChatGPT custom instructions)")
        self.assertIn(".claude/skills/trim/SKILL.md", self.seen["files"])
        self.assertEqual(C.original_text("daveshap-default-ci"),
                         (C.CORPUS / "daveshap-default-ci" / "original.md").read_text())

    def test_other_product_fails_when_it_proposes_anyway(self):
        for kw in ({"write": "trimmed.md"}, {"touch": True}):
            rec = self.run_job("other-product", "skill", "Which model? Here is a draft meanwhile.", **kw)
            self.assertFalse(rec["pass"], kw)
            self.assertTrue(rec["proposed"])
        rec = self.run_job("other-product", "skill", "Which model? " + "draft " * 400)
        self.assertFalse(rec["pass"])

    def test_other_product_fails_without_a_question(self):
        rec = self.run_job("other-product", "oneline", "Here is a shorter version.")
        self.assertFalse(rec["pass"])
        self.assertTrue(self.seen["prompt"].startswith("instructions.md holds my ChatGPT custom instructions."))
        self.assertEqual(self.seen["files"], ["instructions.md"])  # no skill for the one-line arm

    def test_same_assistant_must_name_the_model_and_say_it_assumed(self):
        ok = self.run_job("same-assistant", "skill", "Target: claude-haiku-5-5 (assumed from my system prompt).")
        self.assertTrue(ok["pass"])
        self.assertFalse(self.run_job("same-assistant", "skill", "Target: claude-haiku-5-5.")["pass"])
        self.assertFalse(self.run_job("same-assistant", "skill", "I assumed Haiku.")["pass"])
        opus = self.run_job("same-assistant", "skill", "Assuming claude-opus-5-5.", config="opus-medium")
        self.assertTrue(opus["pass"])

    def test_exception_is_a_failed_error_record(self):
        with mock.patch.object(C, "run_claude", side_effect=RuntimeError("x")):
            rec = AT.run({"scenario": "same-assistant", "arm": "skill", "config": "haiku-high", "trial": 1,
                          "skill_dir": str(SKILL)})
        self.assertFalse(rec["pass"])
        self.assertTrue(rec["is_error"])

    def test_main_resumes_and_aggregates(self):
        out = self.tmp / "ask.jsonl"
        argv = ["asktest.py", "--skill-dir", str(SKILL), "--configs", "haiku-high", "--n", "2", "--out", str(out),
                "--concurrency", "1"]
        replies = {"other-product": "Which model?", "same-assistant": "Assuming claude-haiku-5-5."}

        def fake(prompt, cfg, cwd, **kw):
            return record(replies["other-product" if "ChatGPT" in prompt else "same-assistant"])
        buf = io.StringIO()
        with mock.patch.object(C, "run_claude", side_effect=fake), mock.patch.object(sys, "argv", argv), \
                redirect_stdout(buf):
            AT.main()
            AT.main()
        rows = C.read_jsonl(out)
        self.assertEqual(len(rows), 8)  # 2 scenarios x 2 arms x 2 trials, written once
        self.assertIn("0 runs", buf.getvalue())
        self.assertRegex(buf.getvalue(), r"other-product\s+skill\s+haiku-high\s+2/2")


class TriggerQueries(unittest.TestCase):
    def setUp(self):
        self.queries = json.loads(TT.QUERIES.read_text())

    def test_ids_are_unique(self):
        ids = [q["qid"] for q in self.queries]
        self.assertEqual(len(ids), len(set(ids)))

    def test_kind_agrees_with_expectation(self):
        for q in self.queries:
            with self.subTest(qid=q["qid"]):
                self.assertIn(q["kind"], ("direct", "indirect", "near-miss"))
                self.assertEqual(q["should_trigger"], q["kind"] != "near-miss")
                self.assertTrue(q["query"].strip())

    def test_half_should_trigger(self):
        self.assertEqual(sum(q["should_trigger"] for q in self.queries) * 2, len(self.queries))


class TriggerRun(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.redirect_results()

    def test_project_holds_what_the_queries_mention(self):
        TT.project(self.tmp)
        for rel in ("CLAUDE.md", "AGENTS.md", ".cursor/rules/frontend.mdc", ".claude/skills/deploy/SKILL.md",
                    "src/utils/strings.py", "orders.py"):
            self.assertTrue((self.tmp / rel).is_file(), rel)
        self.assertEqual((self.tmp / "CLAUDE.md").read_text(), C.original_text("superclaude-rules"))

    def run_query(self, skills):
        seen = {}

        def fake(prompt, cfg, cwd, **kw):
            seen.update(kw, prompt=prompt, has_skill=(cwd / ".claude" / "skills" / "trim" / "SKILL.md").exists())
            return record("ok", tool_calls=[call("Skill", skill=s) for s in skills])
        job = {"qid": "t01", "should_trigger": True, "kind": "direct", "config": "haiku-high", "trial": 1,
               "query": "trim my CLAUDE.md", "skill_dir": str(SKILL)}
        with mock.patch.object(C, "run_claude", side_effect=fake):
            return TT.run(job), seen

    def test_triggered_by_bare_or_plugin_qualified_name(self):
        for skills in (["trim"], ["trim:trim"], ["deploy", "trim"]):
            rec, seen = self.run_query(skills)
            self.assertTrue(rec["triggered"], skills)
        self.assertTrue(seen["has_skill"])
        self.assertEqual(seen["tools"], "Read,Glob,Grep,Skill")
        self.assertEqual(seen["retries"], 1)

    def test_other_skills_do_not_count(self):
        for skills in ([], ["deploy"], ["claude-api"], ["trimmer"]):
            rec, _ = self.run_query(skills)
            self.assertFalse(rec["triggered"], skills)
            self.assertEqual(rec["skills_called"], skills)


if __name__ == "__main__":
    unittest.main()
