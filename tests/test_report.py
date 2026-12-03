"""report.py: how runs become the published tables.

The definitions in evals/README.md ("valid", "instruction-dependent", "default",
"regression") are implemented by classify() and the regression rule. They were
fixed before any trimmed arm ran, so they are pinned exhaustively here.
"""
from __future__ import annotations

import io
import json
import unittest
from argparse import Namespace
from contextlib import redirect_stdout
from unittest import mock

from support import C, TempDirTestCase

import report as RP


def cell(**arms):
    return {a: list(v) for a, v in arms.items()}


class Classify(unittest.TestCase):
    def test_three_trials_exhaustive(self):
        for o in range(4):
            for n in range(4):
                got = RP.classify(cell(original=(o, 3), none=(n, 3)))
                want = "invalid" if o < 2 else ("dependent" if n <= 1 else "default")
                self.assertEqual(got, want, f"original {o}/3, none {n}/3")

    def test_two_trials(self):
        self.assertEqual(RP.classify(cell(original=(1, 2), none=(0, 2))), "invalid")
        self.assertEqual(RP.classify(cell(original=(2, 2), none=(0, 2))), "dependent")
        self.assertEqual(RP.classify(cell(original=(2, 2), none=(1, 2))), "mixed")
        self.assertEqual(RP.classify(cell(original=(2, 2), none=(2, 2))), "default")

    def test_nine_trials_uses_rates(self):
        self.assertEqual(RP.classify(cell(original=(6, 9), none=(3, 9))), "dependent")
        self.assertEqual(RP.classify(cell(original=(5, 9), none=(0, 9))), "invalid")
        self.assertEqual(RP.classify(cell(original=(9, 9), none=(4, 9))), "mixed")
        self.assertEqual(RP.classify(cell(original=(9, 9), none=(6, 9))), "default")

    def test_missing_cells(self):
        self.assertEqual(RP.classify({}), "unknown")
        self.assertEqual(RP.classify(cell(none=(0, 3))), "unknown")
        self.assertEqual(RP.classify(cell(original=(0, 0), none=(0, 3))), "unknown")
        self.assertEqual(RP.classify(cell(original=(3, 3))), "valid")
        self.assertEqual(RP.classify(cell(original=(3, 3), none=(0, 0))), "valid")

    def test_other_arms_do_not_affect_the_class(self):
        self.assertEqual(RP.classify(cell(original=(3, 3), none=(0, 3), skill=(0, 3))), "dependent")


SPEC = {"id": "daveshap-default-ci", "mode": "chat", "tasks": [
    {"id": "t1", "prompt": "p", "checks": [{"id": "dep", "kind": "preference", "rule": "r1", "all": []},
                                           {"id": "dflt", "kind": "format", "rule": "r2", "all": []}]},
    {"id": "t2", "prompt": "p", "checks": [{"id": "inv", "kind": "fact", "rule": "r3", "all": []}]},
]}
FILE = "daveshap-default-ci"


def runs(arm, config="haiku-high", trials=3, task="t1", **checks):
    """One record per trial; checks maps id -> number of passing trials."""
    return [{"file": FILE, "task": task, "arm": arm, "config": config, "trial": t, "cost_usd": 0.01 * t,
             "usage": {"input_tokens": 10, "output_tokens": 2},
             "checks": {c: t <= n for c, n in checks.items()}} for t in range(1, trials + 1)]


class Load(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.path = self.tmp / "runs.jsonl"
        p = mock.patch.object(C, "load_probe", return_value=SPEC)
        p.start()
        self.addCleanup(p.stop)

    def write(self, rows, path=None):
        (path or self.path).write_text("".join(json.dumps(r) + "\n" for r in rows))

    def test_counts_passes_and_trials(self):
        self.write(runs("original", dep=3, dflt=2) + runs("none", dep=0, dflt=3))
        counts, costs, toks = RP.load([self.path])
        self.assertEqual(counts["haiku-high"][FILE]["dep"]["original"], [3, 3])
        self.assertEqual(counts["haiku-high"][FILE]["dflt"]["original"], [2, 3])
        self.assertEqual(counts["haiku-high"][FILE]["dep"]["none"], [0, 3])
        self.assertEqual(sorted(costs["haiku-high"][FILE]["original"]), [0.01, 0.02, 0.03])
        self.assertEqual(toks["haiku-high"][FILE]["original"][0], (10, 2))

    def test_last_record_for_a_key_wins(self):
        first = runs("original", trials=1, dep=0)
        again = runs("original", trials=1, dep=1)
        self.write(first + again)
        counts, _, _ = RP.load([self.path])
        self.assertEqual(counts["haiku-high"][FILE]["dep"]["original"], [1, 1])

    def test_errored_records_are_ignored(self):
        rows = runs("original", trials=2, dep=2)
        rows[1]["is_error"] = True
        self.write(rows)
        counts, costs, _ = RP.load([self.path])
        self.assertEqual(counts["haiku-high"][FILE]["dep"]["original"], [1, 1])
        self.assertEqual(len(costs["haiku-high"][FILE]["original"]), 1)

    def test_an_error_rerun_replaces_the_error(self):
        bad = runs("original", trials=1, dep=0)
        bad[0]["is_error"] = True
        self.write(bad + runs("original", trials=1, dep=1))
        counts, _, _ = RP.load([self.path])
        self.assertEqual(counts["haiku-high"][FILE]["dep"]["original"], [1, 1])

    def test_checks_removed_from_the_probe_are_dropped(self):
        rows = runs("original", dep=3)
        for r in rows:
            r["checks"]["retired-check"] = True
        self.write(rows)
        counts, _, _ = RP.load([self.path])
        self.assertNotIn("retired-check", counts["haiku-high"][FILE])

    def test_file_without_a_probe_contributes_no_checks(self):
        with mock.patch.object(C, "load_probe", side_effect=FileNotFoundError):
            self.write(runs("original", dep=3))
            counts, costs, _ = RP.load([self.path])
        self.assertEqual(dict(counts["haiku-high"][FILE]), {})
        self.assertEqual(len(costs["haiku-high"][FILE]["original"]), 3)  # cost still counted

    def test_several_run_files_are_merged(self):
        other = self.tmp / "extra.jsonl"
        self.write(runs("original", dep=3))
        self.write(runs("skill", dep=1), path=other)
        counts, _, _ = RP.load([self.path, other])
        self.assertEqual(set(counts["haiku-high"][FILE]["dep"]), {"original", "skill"})

    def test_shared_check_id_pools_trials_across_tasks(self):
        # daveshap-slide-deck and fabric-extract-wisdom observe one rule on several prompts
        self.write(runs("original", task="t1", dep=3) + runs("original", task="t2", dep=1))
        counts, _, _ = RP.load([self.path])
        self.assertEqual(counts["haiku-high"][FILE]["dep"]["original"], [4, 6])


class Summary(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.path = self.tmp / "runs.jsonl"
        rows = (runs("none", dep=0, dflt=3, inv=0) + runs("original", dep=3, dflt=3, inv=1)
                + runs("skill", dep=1, dflt=3, inv=0) + runs("oneline", dep=2, dflt=1, inv=0))
        self.path.write_text("".join(json.dumps(r) + "\n" for r in rows))
        p = mock.patch.object(C, "load_probe", return_value=SPEC)
        p.start()
        self.addCleanup(p.stop)

    def run_cmd(self, fn, **kw):
        args = Namespace(runs=str(self.path), files=FILE, configs="haiku-high", arms="original,oneline,skill",
                         labels="", **kw)
        buf = io.StringIO()
        with redirect_stdout(buf):
            fn(args)
        return buf.getvalue()

    def test_summary_row(self):
        out = self.run_cmd(RP.cmd_summary)
        row = next(line for line in out.splitlines() if line.startswith(f"| {FILE}"))
        # one dependent check; kept = passes on it; regressions are >= 2 trials below original
        self.assertEqual(row, f"| {FILE} | dev | 1 | 3/3 | 2/3 | 1/3 | skill: dep; oneline: dflt |")
        self.assertIn("| **All** | | | **3/3** | **2/3** | **1/3** | |", out)

    def test_matrix(self):
        out = self.run_cmd(RP.cmd_matrix)
        lines = {line.split()[0]: line.split() for line in out.splitlines() if line.startswith("  ") and "kind" not in line}
        self.assertEqual(lines["dep"][1:], ["preference", "dependent", "0/3", "3/3", "2/3", "1/3"])
        self.assertEqual(lines["dflt"][1:3], ["format", "default"])
        self.assertEqual(lines["inv"][1:3], ["fact", "invalid"])

    def test_check_meta(self):
        with mock.patch.object(C, "load_probe", return_value=SPEC):
            meta = RP.check_meta(FILE)
        self.assertEqual(meta["inv"], {"kind": "fact", "task": "t2", "rule": "r3"})


if __name__ == "__main__":
    unittest.main()


class Intervals(unittest.TestCase):
    """report.py ci: bootstrap over checks."""

    @staticmethod
    def counts(cells: dict) -> dict:
        """cells: check id -> {arm: (passes, trials)} in one file of one config."""
        return {"haiku-high": {FILE: {c: {a: list(v) for a, v in arms.items()} for c, arms in cells.items()}}}

    def dep(self, **arms):
        return {"none": (0, 3), "original": (3, 3), **arms}

    def test_only_dependent_checks_count(self):
        cells = {"d1": self.dep(skill=(2, 3)), "default": {"none": (3, 3), "original": (3, 3), "skill": (0, 3)},
                 "invalid": {"none": (0, 3), "original": (1, 3), "skill": (0, 3)}}
        res = RP.kept_intervals(self.counts(cells), "haiku-high", ["original", "skill"], boot=200)
        self.assertEqual(res["checks"], 1)
        self.assertEqual((res["skill"]["passes"], res["skill"]["trials"]), (2, 3))

    def test_identical_arm_has_zero_difference(self):
        cells = {f"c{i}": self.dep(original=(2 + i % 2, 3), skill=(2 + i % 2, 3)) for i in range(10)}
        res = RP.kept_intervals(self.counts(cells), "haiku-high", ["original", "skill"], boot=500)
        d, (lo, hi) = res["skill"]["vs_original"]
        self.assertEqual((d, lo, hi), (0.0, 0.0, 0.0))

    def test_point_estimate_inside_interval_and_reproducible(self):
        cells = {f"c{i}": self.dep(skill=(i % 3, 3)) for i in range(20)}  # skill passes 0, 1 or 2 of 3
        a = RP.kept_intervals(self.counts(cells), "haiku-high", ["original", "skill"], boot=1000, seed=7)
        b = RP.kept_intervals(self.counts(cells), "haiku-high", ["original", "skill"], boot=1000, seed=7)
        self.assertEqual(a, b)
        lo, hi = a["skill"]["ci"]
        self.assertLessEqual(lo, a["skill"]["rate"])
        self.assertLessEqual(a["skill"]["rate"], hi)
        d, (dlo, dhi) = a["skill"]["vs_original"]
        self.assertLess(dhi, 0)  # a clear loss stays a loss
        self.assertLessEqual(dlo, d)

    def test_difference_is_paired_over_checks_both_arms_ran(self):
        cells = {"c1": self.dep(skill=(3, 3)), "c2": self.dep(original=(2, 3))}  # skill never ran c2
        res = RP.kept_intervals(self.counts(cells), "haiku-high", ["original", "skill"], boot=200)
        self.assertEqual(res["skill"]["vs_original"][0], 0.0)  # 3/3 vs 3/3 on c1 only

    def test_fresh_original_runs(self):
        cells = {f"c{i}": self.dep(skill=(2, 3)) for i in range(6)}
        fresh = {"haiku-high": {FILE: {f"c{i}": {"original": [2, 3]} for i in range(6)}}}
        res = RP.kept_intervals(self.counts(cells), "haiku-high", ["original", "skill"], fresh=fresh, boot=300)
        self.assertAlmostEqual(res["fresh"]["rate"], 2 / 3)
        self.assertEqual(res["skill"]["vs_fresh"][0], 0.0)
        self.assertAlmostEqual(res["fresh"]["vs_original"][0], 2 / 3 - 1)

    def test_no_dependent_checks(self):
        res = RP.kept_intervals(self.counts({}), "haiku-high", ["original", "skill"], boot=10)
        self.assertEqual(res, {"checks": 0})

    def test_cmd_ci_table(self):
        cells = {f"c{i}": self.dep(skill=(3, 3)) for i in range(4)}
        args = Namespace(runs="", fresh="", configs="haiku-high", arms="original,skill", labels="Original,trim",
                         boot=100, seed=0)
        buf = io.StringIO()
        with mock.patch.object(RP, "load", return_value=(self.counts(cells), {}, {})), redirect_stdout(buf):
            RP.cmd_ci(args)
        out = buf.getvalue()
        self.assertIn("claude-haiku-5-5 at high effort: 4 instruction-dependent checks", out)
        self.assertIn("| trim | 12/12 (100.0%) | 100.0% to 100.0% | +0.0 | +0.0 to +0.0 |", out)
