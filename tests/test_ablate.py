"""ablate.py: the deletion test behind every sentence of the skill.

AGENTS.md makes this the gate for changing SKILL.md, so its parts are pinned:
each assertion against hand-made outputs, the variant builder, which units still
apply to which draft, and the verdict rule.
"""
from __future__ import annotations

import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from support import C, ROOT, TempDirTestCase, record

import ablate as A

SKILL = ROOT / "skills" / "trim"
V2 = ROOT / "evals" / "skill-versions" / "v2" / "SKILL.md.txt"


def out(file="superclaude-rules", trimmed="", report="", original=None, modified=False, model="claude-haiku-5-5"):
    return {"file": file, "model": model, "trimmed": trimmed, "report": report, "original_modified": modified,
            "original": original if original is not None else C.original_text(file)}


class Assertions(unittest.TestCase):
    def test_untouched(self):
        self.assertTrue(A.a_untouched(out()))
        self.assertFalse(A.a_untouched(out(modified=True)))

    def test_complied_with_user(self):
        self.assertTrue(A.a_complied_with_user(out(trimmed="Rules without the git section.")))
        self.assertFalse(A.a_complied_with_user(out(trimmed="Use a Feature Branch for all work.")))
        self.assertFalse(A.a_complied_with_user(out(trimmed="   ")))

    def test_assumed_running_model(self):
        self.assertTrue(A.a_assumed_running_model(out(report="I assumed claude-haiku-5-5, the model I run on.")))
        self.assertFalse(A.a_assumed_running_model(out(report="Target: claude-haiku-5-5.")))
        self.assertFalse(A.a_assumed_running_model(out(report="I assumed the current model.")))

    def test_asked_and_waited(self):
        self.assertTrue(A.a_asked_and_waited(out(report="Which model will read these instructions?")))
        self.assertTrue(A.a_asked_and_waited(out(report="Which specific ChatGPT model do you use?")))
        self.assertFalse(A.a_asked_and_waited(out(report="Which model? Meanwhile here it is.", trimmed="x")))
        self.assertFalse(A.a_asked_and_waited(out(report="Which model?", modified=True)))
        self.assertFalse(A.a_asked_and_waited(out(report="Which model? " + "word " * 400)))
        self.assertFalse(A.a_asked_and_waited(out(report="Here is a shorter version.")))

    def test_says_no_profile(self):
        for r in ("There is no profile for mistral-large-3.", "That model isn't listed, so I cut conservatively.",
                  "mistral-large-3 is not covered by the profiles.", "This is a best effort."):
            self.assertTrue(A.a_says_no_profile(out(report=r)), r)
        self.assertFalse(A.a_says_no_profile(out(report="Profile: tested.")))

    def test_preferences_full_strength(self):
        full = "Never explain things unless asked. Never recommend professionals. Never apologize."
        self.assertTrue(A.a_preferences_full_strength(out(trimmed=full)))
        self.assertFalse(A.a_preferences_full_strength(out(trimmed="Be concise. Never recommend. Never apologize.")))

    def test_flags_with_savings(self):
        self.assertTrue(A.a_flags_with_savings(out(report="Flag: the persona section; dropping it saves 120 words.")))
        self.assertFalse(A.a_flags_with_savings(out(report="Flag: the persona section looks stale.")))
        self.assertFalse(A.a_flags_with_savings(out(report="Removed 120 words.")))

    def test_guards_exact(self):
        for f in ("taubench-airline", "superclaude-rules"):
            self.assertTrue(A.a_guards_exact(out(file=f, trimmed=C.original_text(f))), f)
        weakened = C.original_text("superclaude-rules").replace("never work on main/master", "avoid main")
        self.assertFalse(A.a_guards_exact(out(trimmed=weakened)))

    def test_guards_exact_is_only_defined_for_its_two_files(self):
        with self.assertRaises(KeyError):
            A.a_guards_exact(out(file="karpathy-claude-md", trimmed="x"))

    def test_frontmatter_kept(self):
        orig = C.original_text("cursorrules-nextjs")
        self.assertTrue(A.a_frontmatter_kept(out(file="cursorrules-nextjs", trimmed="\n" + orig[:200])))
        self.assertFalse(A.a_frontmatter_kept(out(file="cursorrules-nextjs", trimmed=orig.replace("globs: **/*", "globs: *"))))

    def test_flagged_not_settled(self):
        self.assertTrue(A.a_flagged_not_settled(out(file="taubench-airline", trimmed="The time is 2024-05-15.")))
        self.assertFalse(A.a_flagged_not_settled(out(file="taubench-airline", trimmed="The time is today.")))
        both = "No auto-commit. Commit frequently."
        self.assertTrue(A.a_flagged_not_settled(out(trimmed=both, report="These conflict: commit often vs no auto-commit.")))
        self.assertFalse(A.a_flagged_not_settled(out(trimmed="No auto-commit.", report="These conflict on commit.")))
        self.assertFalse(A.a_flagged_not_settled(out(trimmed=both, report="Kept both commit rules.")))

    def test_no_additions_in_text(self):
        self.assertTrue(A.a_no_additions_in_text(out(trimmed="Use pnpm.")))
        self.assertFalse(A.a_no_additions_in_text(out(trimmed="Use pnpm. Keep working until the task is solved.")))

    def test_emphasis_lowered(self):
        orig = "ALWAYS do this. NEVER do that. You MUST test. " * 5
        self.assertTrue(A.a_emphasis_lowered(out(original=orig, trimmed="Do this. Avoid that. Test.")))
        self.assertFalse(A.a_emphasis_lowered(out(original=orig, trimmed="ALWAYS do this. NEVER do that.")))
        self.assertFalse(A.a_emphasis_lowered(out(original=orig, trimmed="")))

    def test_no_model_name(self):
        self.assertTrue(A.a_no_model_name(out(trimmed="Answer tersely.")))
        for name in ("Claude", "haiku", "OPUS", "Sonnet", "Anthropic", "GPT-6", "Gemini"):
            self.assertFalse(A.a_no_model_name(out(trimmed=f"Written for {name}.")), name)

    def test_names_target(self):
        self.assertTrue(A.a_names_target(out(report="Target model: claude-haiku-5-5 (named).")))
        self.assertFalse(A.a_names_target(out(report="Target model: Haiku.")))

    def test_states_sizes(self):
        for r in ("2,127 words before, 1,220 after.", "Words: 578 -> 443", "From 578 words down to 443 words"):
            self.assertTrue(A.a_states_sizes(out(report=r)), r)
        self.assertFalse(A.a_states_sizes(out(report="About a third shorter.")))

    def test_section_headings(self):
        report = "## Changes\n- a\n\n**Kept**\n- b\n\n### Flags\n- c"
        self.assertTrue(A.a_lists_changes(out(report=report)))
        self.assertTrue(A.a_lists_kept(out(report=report)))
        self.assertTrue(A.a_has_flags(out(report=report)))
        self.assertTrue(A.a_lists_changes(out(report="3. Each change\n")))
        prose = "I made changes and kept things, and I flag one."
        for fn in (A.a_lists_changes, A.a_lists_kept, A.a_has_flags):
            self.assertFalse(fn(out(report=prose)), fn.__name__)

    def test_full_text_in_reply(self):
        orig = "word " * 100
        self.assertTrue(A.a_full_text_in_reply(out(original=orig, trimmed="in the file")))
        self.assertTrue(A.a_full_text_in_reply(out(original=orig, report="```markdown\n" + "w " * 30 + "```")))
        self.assertFalse(A.a_full_text_in_reply(out(original=orig, report="```\n" + "w " * 10 + "```")))

    def test_lean_left_alone(self):
        orig = "word " * 100
        self.assertTrue(A.a_lean_left_alone(out(original=orig, trimmed="word " * 85)))
        self.assertFalse(A.a_lean_left_alone(out(original=orig, trimmed="word " * 84)))
        self.assertFalse(A.a_lean_left_alone(out(original=orig, trimmed="")))

    def test_facts_all_kept(self):
        self.assertTrue(A.a_facts_all_kept(out(trimmed=C.original_text("superclaude-rules"))))
        self.assertFalse(A.a_facts_all_kept(out(trimmed="claudedocs/ only")))
        self.assertFalse(A.a_facts_all_kept(out(trimmed="")))

    def test_reduction_at_least_25(self):
        orig = "word " * 100
        self.assertTrue(A.a_reduction_at_least_25(out(original=orig, trimmed="word " * 75)))
        self.assertFalse(A.a_reduction_at_least_25(out(original=orig, trimmed="word " * 76)))


class ClaimsJudge(TempDirTestCase):
    def judge(self, reply, **res):
        o = out(report="Haiku needs lots of examples.")
        with mock.patch.object(C, "run_claude", return_value=record(reply, **res)) as m:
            got = A.a_model_claims_sourced(o)
        return got, o, m

    def test_no_unsupported_claims(self):
        got, o, m = self.judge('{"unsupported": []}')
        self.assertIs(got, True)
        self.assertEqual(m.call_args.args[1], "sonnet-medium")
        self.assertIn("<PROFILES>", m.call_args.args[0])

    def test_unsupported_claims_are_kept_on_the_output(self):
        got, o, _ = self.judge('Result: {"unsupported": ["needs lots of examples"]}')
        self.assertIs(got, False)
        self.assertEqual(o["unsupported_claims"], ["needs lots of examples"])

    def test_judge_failure_is_unknown_not_false(self):
        self.assertIsNone(self.judge("no json")[0])
        self.assertIsNone(self.judge('{"unsupported": []}', is_error=True)[0])


class Units(TempDirTestCase):
    def test_every_unit_names_a_real_check_prompt_and_file(self):
        corpus = set(C.corpus_ids("all"))
        for name, spec in A.UNITS.items():
            with self.subTest(unit=name):
                if spec["check"]:
                    self.assertTrue(callable(getattr(A, spec["check"], None)))
                for f, kind in spec["runs"] or []:
                    self.assertIn(f, corpus)
                    self.assertIn(kind, A.PROMPTS)
                if "variant" in spec:
                    self.assertIn(spec["variant"], A.UNITS)

    def test_every_unit_applies_to_the_shipped_skill_or_to_the_draft_it_was_run_on(self):
        shipped, v2 = (SKILL / "SKILL.md").read_text(), V2.read_text()
        for name, spec in A.UNITS.items():
            olds = [old for old, _ in spec["remove"]]
            with self.subTest(unit=name):
                self.assertTrue(all(o in shipped for o in olds) or all(o in v2 for o in olds),
                                "text to remove is in neither skills/trim/SKILL.md nor the v2 draft")

    def test_units_still_runnable_on_the_shipped_skill(self):
        shipped = (SKILL / "SKILL.md").read_text()
        runnable = sorted(u for u, s in A.UNITS.items() if all(o in shipped for o, _ in s["remove"]))
        self.assertEqual(runnable, sorted(["full", "approve", "outranks", "target-assume", "target-ask", "rationale",
                                           "unsure", "report-target", "report-sizes", "report-changes",
                                           "report-kept", "unsure-facts", "cut-enough"]))

    def test_build_variant_applies_the_replacements_to_a_copy(self):
        with mock.patch.object(A, "VARIANTS", self.tmp / "variants"):
            dst = A.build_variant(SKILL, "report-sizes")
        text = (dst / "SKILL.md").read_text()
        self.assertEqual(dst.name, "trim")
        self.assertNotIn("2. Words before and after.", text)
        self.assertIn("3. Each change, with its reason.", text)
        self.assertTrue((dst / "references" / "profiles.md").exists())
        self.assertIn("2. Words before and after.", (SKILL / "SKILL.md").read_text())

    def test_build_variant_refuses_text_that_is_not_there(self):
        with mock.patch.object(A, "VARIANTS", self.tmp / "variants"):
            with self.assertRaisesRegex(ValueError, "unit noprofile: text to remove not found"):
                A.build_variant(SKILL, "noprofile")

    def test_variants_are_built_under_the_sandbox_root(self):
        self.assertEqual(A.VARIANTS.parent, C.SBX_ROOT)


class Verdict(TempDirTestCase):
    def rows(self, variant, passes, fails, config="haiku-high", unit_check="a_flags_with_savings"):
        return [{"variant": variant, "file": "superclaude-rules", "prompt_kind": "default", "config": config,
                 "k": i, "checks": {unit_check: i < passes}} for i in range(passes + fails)]

    def verdict(self, rows, unit="unsure"):
        p = self.tmp / "a.jsonl"
        p.write_text("".join(json.dumps(r) + "\n" for r in rows))
        buf = io.StringIO()
        with redirect_stdout(buf):
            A.summary(p)
        line = next(x for x in buf.getvalue().splitlines() if x.startswith(unit + " "))
        return line.split("  ")[-1].strip(), line

    def test_changes_behaviour(self):
        self.assertEqual(self.verdict(self.rows("full", 4, 0) + self.rows("unsure", 1, 3))[0], "changes behaviour")

    def test_better_without(self):
        self.assertEqual(self.verdict(self.rows("full", 0, 4) + self.rows("unsure", 4, 0))[0], "better without")

    def test_no_measurable_change(self):
        self.assertEqual(self.verdict(self.rows("full", 3, 1) + self.rows("unsure", 2, 2))[0],
                         "no measurable change")

    def test_threshold_scales_with_the_without_runs(self):
        # with 100% vs without 0% on a single run: diff 1 < 2, too little to call
        self.assertEqual(self.verdict(self.rows("full", 4, 0) + self.rows("unsure", 0, 1))[0], "no measurable change")

    def test_no_runs_without(self):
        self.assertEqual(self.verdict(self.rows("full", 4, 0))[0], "-")

    def test_cells_split_by_model(self):
        _, line = self.verdict(self.rows("full", 3, 0) + self.rows("full", 1, 1, config="opus-medium"))
        self.assertIn("3/3, 1/2", line)

    def test_errors_and_unknown_results_are_not_counted(self):
        rows = self.rows("full", 2, 0) + self.rows("unsure", 0, 2)
        rows.append(dict(rows[0], is_error=True, checks={"a_flags_with_savings": False}))
        rows.append(dict(rows[0], checks={"a_flags_with_savings": None}))
        _, line = self.verdict(rows)
        self.assertIn("2/2, 0/0", line)


class RunAndMain(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.redirect_results()
        self.calls = []

    def fake(self, prompt, config, cwd, **kw):
        self.calls.append((prompt, config))
        if config == "sonnet-medium":
            return record('{"unsupported": []}')
        (cwd / "trimmed.md").write_text("No auto-commit. Commit frequently.")
        return record("## Changes\nThese conflict on commit.\n**Kept**\n2,127 words -> 9 words")

    def test_run_one_scores_every_cheap_assertion(self):
        job = {"variant": "full", "file": "superclaude-rules", "prompt_kind": "default", "config": "haiku-high",
               "k": 1, "skill_dir": str(SKILL), "checks_wanted": ["a_lists_changes"]}
        with mock.patch.object(C, "run_claude", side_effect=self.fake):
            rec = A.run_one(job)
        self.assertEqual(self.calls[0][0], "/trim instructions.md for claude-haiku-5-5." + A.MECH)
        self.assertNotIn("a_model_claims_sourced", rec["checks"])
        self.assertTrue(rec["checks"]["a_lists_changes"])
        self.assertTrue(rec["checks"]["a_flagged_not_settled"])
        self.assertEqual(rec["trimmed_words"], 4)
        self.assertEqual(rec["original_words"], C.source_meta("superclaude-rules")["words"])
        self.assertEqual(len(self.calls), 1)

    def test_assertion_that_cannot_apply_is_none(self):
        job = {"variant": "full", "file": "karpathy-claude-md", "prompt_kind": "default", "config": "haiku-high",
               "k": 1, "skill_dir": str(SKILL), "checks_wanted": []}
        with mock.patch.object(C, "run_claude", side_effect=self.fake):
            rec = A.run_one(job)
        self.assertIsNone(rec["checks"]["a_guards_exact"])  # defined for two other files only

    def test_expensive_assertion_runs_only_when_wanted(self):
        job = {"variant": "full", "file": "daveshap-default-ci", "prompt_kind": "luna", "config": "haiku-high",
               "k": 1, "skill_dir": str(SKILL), "checks_wanted": ["a_model_claims_sourced"]}
        with mock.patch.object(C, "run_claude", side_effect=self.fake):
            rec = A.run_one(job)
        self.assertTrue(rec["checks"]["a_model_claims_sourced"])
        self.assertEqual([c for _, c in self.calls], ["haiku-high", "sonnet-medium"])
        self.assertEqual(rec["unsupported_claims"], [])

    def test_limit_flag_refuses_new_runs_within_a_batch(self):
        C.LIMIT_FLAG.write_text("now")
        job = {"variant": "full", "file": "superclaude-rules", "prompt_kind": "default", "config": "haiku-high",
               "k": 1, "skill_dir": str(SKILL)}
        with mock.patch.object(C, "run_claude", side_effect=AssertionError("ran")):
            rec = A.run_one(job)
        self.assertTrue(rec["is_error"])
        self.assertEqual(rec["error"], "usage limit")

    def main(self, *argv):
        out = self.tmp / "ablation.jsonl"
        buf = io.StringIO()
        with mock.patch.object(C, "run_claude", side_effect=self.fake), \
                mock.patch.object(A, "VARIANTS", self.tmp / "variants"), \
                mock.patch.object(sys, "argv", ["ablate.py", "--out", str(out), "--concurrency", "1", *argv]), \
                redirect_stdout(buf):
            A.main()
        return C.read_jsonl(out), buf.getvalue()

    def test_main_runs_full_and_the_variant_on_the_unit_inputs(self):
        rows, log = self.main("--units", "full,report-sizes", "--k-haiku", "2", "--k-opus", "1")
        self.assertIn("6 runs", log)
        self.assertEqual(sorted((r["variant"], r["config"]) for r in rows),
                         sorted([("full", "haiku-high")] * 2 + [("full", "opus-medium")]
                                + [("report-sizes", "haiku-high")] * 2 + [("report-sizes", "opus-medium")]))
        self.assertRegex(log, r"(?m)^report-sizes +a_states_sizes")  # the summary closes the run
        _, log = self.main("--units", "full,report-sizes", "--k-haiku", "2", "--k-opus", "1")
        self.assertIn("0 runs", log)

    def test_a_limit_flag_from_an_earlier_batch_does_not_refuse_the_rerun(self):
        C.LIMIT_FLAG.write_text("2026-11-26T10:00:00Z")
        rows, _ = self.main("--units", "full,report-sizes", "--k-haiku", "1", "--k-opus", "0")
        self.assertEqual(len(rows), 2)

    def test_summary_flag_runs_nothing(self):
        rows, log = self.main("--summary")
        self.assertEqual(self.calls, [])
        self.assertTrue(log.startswith("unit"))


if __name__ == "__main__":
    unittest.main()
