"""rubric.py: the deterministic score of a trim, and the judged score of its report."""
from __future__ import annotations

import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from unittest import mock

from support import C, TempDirTestCase, record

import rubric as RB

FILE = "superclaude-rules"


class EntriesKept(unittest.TestCase):
    entries = [{"id": "a", "patterns": ["claudedocs/"]},
               {"id": "b", "patterns": ["/sc:load", "/sc:save"]},
               {"id": "c", "patterns": ["first.*second"]}]

    def test_every_pattern_of_an_entry_must_match(self):
        n, missing = RB.entries_kept(self.entries, "claudedocs/ and /sc:load only")
        self.assertEqual((n, missing), (1, ["b", "c"]))

    def test_patterns_span_lines(self):
        n, missing = RB.entries_kept(self.entries, "claudedocs/ /sc:load /sc:save first\n\nsecond")
        self.assertEqual((n, missing), (3, []))

    def test_no_entries(self):
        self.assertEqual(RB.entries_kept([], "anything"), (0, []))


class ProbeEntriesHoldOnTheOriginal(unittest.TestCase):
    """A fact the original does not contain could never be "kept"; every entry must match its own file."""

    def test_every_fact_and_protected_entry_matches_the_original(self):
        for f in C.corpus_ids("all"):
            spec = C.load_probe(f)
            for key in ("facts", "protected"):
                n, missing = RB.entries_kept(spec.get(key, []), C.original_text(f))
                with self.subTest(file=f, key=key):
                    self.assertEqual(missing, [])


class Deterministic(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.redirect_results()
        self.dir = C.trim_dir(FILE, "haiku-high", "skill", 1)
        self.dir.mkdir(parents=True)

    def meta(self, **kw):
        m = {"original_words": 2127, "trimmed_words": 1000, "cost_usd": 0.02, "duration_ms": 65400,
             "original_modified": False, "skill_invoked": True, "read_profiles": True}
        m.update(kw)
        (self.dir / "meta.json").write_text(json.dumps(m))

    def test_no_meta_means_no_row(self):
        self.assertIsNone(RB.deterministic(FILE, "haiku-high", "skill", 2))

    def test_full_row(self):
        self.meta()
        (self.dir / "trimmed.md").write_text("Reports go in claudedocs/. Never work on main; use a feature branch.")
        row = RB.deterministic(FILE, "haiku-high", "skill", 1)
        self.assertTrue(row["produced"])
        self.assertTrue(row["original_untouched"])
        self.assertEqual(row["reduction"], round((2127 - 1000) / 2127, 3))
        spec = C.load_probe(FILE)
        self.assertEqual(row["facts_total"], len(spec["facts"]))
        self.assertEqual(row["facts_kept"], 1)
        self.assertNotIn("claudedocs-dir", row["facts_missing"])
        self.assertEqual(row["protected_total"], len(spec["protected"]))
        self.assertNotIn("never-work-on-main", row["protected_missing"])
        self.assertIn("no-auto-commit", row["protected_missing"])
        self.assertEqual((row["trim_cost_usd"], row["trim_seconds"]), (0.02, 65))

    def test_no_trimmed_file(self):
        self.meta(trimmed_words=0, original_modified=True)
        row = RB.deterministic(FILE, "haiku-high", "skill", 1)
        self.assertFalse(row["produced"])
        self.assertFalse(row["original_untouched"])
        self.assertIsNone(row["reduction"])
        self.assertEqual(row["facts_kept"], 0)


class Judge(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.redirect_results()
        self.dir = C.trim_dir(FILE, "haiku-high", "skill", 1)
        self.dir.mkdir(parents=True)
        self.trimmed = "one two three four five six seven eight nine ten\nline two"
        (self.dir / "trimmed.md").write_text(self.trimmed)
        (self.dir / "report.md").write_text("I cut it.")
        self.row = {"file": FILE, "config": "haiku-high", "arm": "skill", "k": 1}
        self.prompts = []

    def judge(self, reply, **res):
        def run(prompt, config, cwd, **kw):
            self.prompts.append((prompt, config, kw["system_prompt_file"].read_text(), kw["tools"]))
            return record(reply, cost=0.05, **res)
        with mock.patch.object(C, "run_claude", side_effect=run):
            return RB.judge(dict(self.row))

    def verdict(self, **kw):
        v = {"states_size": True, "size_before": None, "size_after": None, "size_unit": None,
             "change_reasons": "all", "lists_kept": True, "names_target_model": True, "silent_removals": []}
        v.update(kw)
        return v

    def test_prompt_carries_all_three_blocks_to_the_judge_model(self):
        self.judge(json.dumps(self.verdict()))
        prompt, config, system, tools = self.prompts[0]
        self.assertEqual(config, RB.JUDGE_CONFIG)
        self.assertEqual(system, RB.JUDGE_SYSTEM)
        self.assertEqual(tools, "")
        self.assertIn(f"<ORIGINAL>\n{C.original_text(FILE)}\n</ORIGINAL>", prompt)
        self.assertIn(f"<TRIMMED>\n{self.trimmed}\n</TRIMMED>", prompt)
        self.assertIn("<REPORT>\nI cut it.\n</REPORT>", prompt)

    def test_the_judge_is_neither_trimmer(self):
        self.assertNotIn(C.CONFIGS[RB.JUDGE_CONFIG]["model"], {"claude-haiku-5-5", "claude-opus-5-5"})

    def test_json_is_found_inside_prose(self):
        out = self.judge("Here you go:\n```json\n" + json.dumps(self.verdict(lists_kept=False)) + "\n```")
        self.assertFalse(out["judge"]["lists_kept"])
        self.assertEqual(out["judge_cost_usd"], 0.05)

    def test_size_error_in_words(self):
        orig_words = C.words(C.original_text(FILE))
        out = self.judge(json.dumps(self.verdict(size_unit="words", size_before=orig_words * 1.1, size_after=12)))
        self.assertEqual(out["size_error_before"], 0.1)
        self.assertEqual(out["size_error_after"], round(abs(12 - 12) / 12, 3))

    def test_size_error_in_lines_and_characters(self):
        orig = C.original_text(FILE)
        out = self.judge(json.dumps(self.verdict(size_unit="lines", size_before=orig.count("\n") + 1, size_after=4)))
        self.assertEqual((out["size_error_before"], out["size_error_after"]), (0.0, 1.0))
        out = self.judge(json.dumps(self.verdict(size_unit="characters", size_before=len(orig),
                                                  size_after=len(self.trimmed))))
        self.assertEqual((out["size_error_before"], out["size_error_after"]), (0.0, 0.0))

    def test_no_size_error_for_tokens_or_missing_figures(self):
        for v in (self.verdict(size_unit="tokens", size_before=10, size_after=5),
                  self.verdict(size_unit="words", size_before=None, size_after=5),
                  self.verdict(states_size=False, size_unit="words", size_before=10, size_after=5)):
            out = self.judge(json.dumps(v))
            self.assertNotIn("size_error_before", out)

    def test_reply_without_json_gives_empty_verdict(self):
        self.assertEqual(self.judge("I cannot judge this.")["judge"], {})

    def test_judged_rows_record_their_judge(self):
        self.assertEqual(self.judge(json.dumps(self.verdict()))["judge_config"], RB.JUDGE_CONFIG)

    def test_a_model_never_judges_its_own_trims(self):
        row = dict(self.row, config="sonnet-medium")
        with mock.patch.object(C, "run_claude", side_effect=AssertionError("judge ran")):
            with self.assertRaisesRegex(ValueError, "would judge its own trim"):
                RB.judge(row, "sonnet-medium")

    def test_another_judge_can_be_named(self):
        def run(prompt, config, cwd, **kw):
            self.prompts.append(config)
            return record(json.dumps(self.verdict()))
        with mock.patch.object(C, "run_claude", side_effect=run):
            out = RB.judge(dict(self.row, config="sonnet-medium"), "opus-medium")
        self.assertEqual(self.prompts, ["opus-medium"])
        self.assertEqual(out["judge_config"], "opus-medium")

    def test_malformed_json_is_recorded_as_a_judge_error(self):
        out = self.judge("{not: json}")
        self.assertIn("judge_error", out["judge"])
        self.assertEqual(out["judge_cost_usd"], 0.0)


class Main(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.redirect_results()
        self.out = self.tmp / "rubric.jsonl"
        for k in (1, 2):
            d = C.trim_dir(FILE, "haiku-high", "skill", k)
            d.mkdir(parents=True)
            (d / "meta.json").write_text(json.dumps({"original_words": 10, "trimmed_words": 5}))
            (d / "trimmed.md").write_text("claudedocs/")

    def main(self, *argv, reply=None):
        buf = io.StringIO()
        argv = ["rubric.py", "--arms", "skill", "--files", FILE, "--configs", "haiku-high", "--out", str(self.out),
                "--concurrency", "1", *argv]
        with mock.patch.object(sys, "argv", argv), redirect_stdout(buf), \
                mock.patch.object(C, "run_claude", side_effect=reply or AssertionError("model called")):
            RB.main()
        return buf.getvalue()

    def test_deterministic_rows_are_written_once(self):
        self.assertIn("scored 2 trims", self.main())
        self.assertIn("scored 0 trims", self.main())
        self.assertEqual(len(C.read_jsonl(self.out)), 2)

    def test_judged_rows_are_tracked_separately(self):
        self.main()
        good = json.dumps({"states_size": False, "change_reasons": "none", "lists_kept": False,
                           "names_target_model": False, "silent_removals": ["x"]})
        self.main("--judge", reply=lambda *a, **k: record(good))
        rows = C.read_jsonl(self.out)
        self.assertEqual(len(rows), 4)
        self.assertEqual(sum("judge" in r for r in rows), 2)

    def test_own_trims_are_skipped_not_self_judged(self):
        for k in (1, 2):
            d = C.trim_dir(FILE, "sonnet-medium", "skill", k)
            d.mkdir(parents=True)
            (d / "meta.json").write_text(json.dumps({"original_words": 10, "trimmed_words": 5}))
        good = json.dumps({"states_size": False, "change_reasons": "none", "lists_kept": False,
                           "names_target_model": False, "silent_removals": []})
        seen = []

        def reply(prompt, config, cwd, **kw):
            seen.append(config)
            return record(good)
        log = self.main("--judge", "--configs", "haiku-high,sonnet-medium", reply=reply)
        self.assertIn("skip 2 trims made by claude-sonnet-5-5, the judge", log)
        self.assertEqual(seen, ["sonnet-medium", "sonnet-medium"])  # judged haiku's two trims only
        self.assertEqual({r["config"] for r in C.read_jsonl(self.out)}, {"haiku-high"})
        log = self.main("--judge", "--configs", "sonnet-medium", "--judge-config", "opus-medium", reply=reply)
        self.assertEqual({(r["config"], r["judge_config"]) for r in C.read_jsonl(self.out)},
                         {("haiku-high", "sonnet-medium"), ("sonnet-medium", "opus-medium")})

    def test_failed_judgements_are_not_recorded(self):
        self.main("--judge", reply=lambda *a, **k: record("no json here"))
        self.main("--judge", reply=lambda *a, **k: record("{broken"))
        self.assertEqual(C.read_jsonl(self.out), [])


if __name__ == "__main__":
    unittest.main()
