"""Every published number, recomputed from evals/results/.

AGENTS.md: "Every number in README.md, evals/RESULTS.md and docs/launch-post.md
comes from files in evals/results/." These tests make that mechanical. The
per-model tables in RESULTS.md must equal `report.py full` byte for byte; the
hand-written figures around them (headline, target-model handling, triggering,
spend, the deletion test in ITERATIONS.md) are recomputed from the raw records.

If one fails after new runs, regenerate the tables
(`python3 evals/harness/report.py full ...`, see GOLDEN_ARGS) and update the
prose to match; do not edit the expected values here to fit the prose.
"""
from __future__ import annotations

import io
import json
import re
import statistics as st
import unittest
from argparse import Namespace
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from pathlib import Path

from support import C, ROOT

import ablate as A
import report as RP

RESULTS_MD = (C.EVALS / "RESULTS.md").read_text()
README = (ROOT / "README.md").read_text()
LAUNCH = (ROOT / "docs" / "launch-post.md").read_text()
ITERATIONS = (C.EVALS / "ITERATIONS.md").read_text()

GOLDEN_ARGS = Namespace(runs="", configs="haiku-high,opus-medium", arms="original,oneline,builtin,skill",
                        labels="Original,One-line,Built-in,trim")

_generated = None


def generated() -> str:
    """`report.py full --configs haiku-high,opus-medium --arms original,oneline,builtin,skill
    --labels Original,One-line,Built-in,trim`"""
    global _generated
    if _generated is None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            RP.cmd_full(Namespace(**vars(GOLDEN_ARGS)))
        _generated = buf.getvalue()
    return _generated


def section(config: str) -> str:
    model = C.CONFIGS[config]["model"]
    text = generated()
    start = text.index(f"## {model} at ")
    nxt = text.find("\n## ", start + 1)
    return text[start:nxt if nxt > 0 else None]


def bold_cells(row: str) -> list[str]:
    return re.findall(r"\*\*([^*]+)\*\*", row)[1:]


def totals(config: str) -> dict:
    s = section(config)
    size = bold_cells(next(ln for ln in s.splitlines() if ln.startswith("| **All files**")))
    kept = bold_cells(next(ln for ln in s.splitlines() if ln.startswith("| **All** |")))
    cut = dict(zip(("oneline", "builtin", "skill"), (c.lstrip("-") for c in size)))
    return {"cut": cut, "kept": dict(zip(("none", "original", "oneline", "builtin", "skill"), kept))}


def rubric(config: str, arm: str) -> list[dict]:
    return [r for r in C.read_jsonl(C.RESULTS / "rubric.jsonl")
            if "judge" in r and r["config"] == config and r["arm"] == arm]


class GeneratedTables(unittest.TestCase):
    def test_results_md_per_model_tables_are_exactly_report_full(self):
        start = RESULTS_MD.index("## claude-haiku-5-5 at high effort")
        end = RESULTS_MD.index("\n## Target-model handling")
        self.maxDiff = None
        self.assertEqual(RESULTS_MD[start:end].strip("\n"), generated().strip("\n"))

    def test_report_full_is_deterministic(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            RP.cmd_full(Namespace(**vars(GOLDEN_ARGS)))
        self.assertEqual(buf.getvalue(), generated())


class Headline(unittest.TestCase):
    def setUp(self):
        self.h, self.o = totals("haiku-high"), totals("opus-medium")

    def test_results_md(self):
        h, o = self.h, self.o
        for row in (f"| No instructions | | {h['kept']['none']} | | {o['kept']['none']} |",
                    f"| Original | | {h['kept']['original']} | | {o['kept']['original']} |",
                    f"| One-line request, no skill | {h['cut']['oneline']} | {h['kept']['oneline']} | "
                    f"{o['cut']['oneline']} | {o['kept']['oneline']} |",
                    f"| Claude Code's built-in audit | {h['cut']['builtin']} | {h['kept']['builtin']} | "
                    f"{o['cut']['builtin']} (4 dev files only) | {o['kept']['builtin']} (4 dev files only) |",
                    f"| trim | {h['cut']['skill']} | {h['kept']['skill']} | {o['cut']['skill']} | {o['kept']['skill']} |"):
            self.assertIn(row, RESULTS_MD)

    def test_readme(self):
        h, o = self.h, self.o
        for row in (f"| Original | | {h['kept']['original']} | | {o['kept']['original']} |",
                    f"| One-line request, no skill | {h['cut']['oneline']} | {h['kept']['oneline']} | "
                    f"{o['cut']['oneline']} | {o['kept']['oneline']} |",
                    f"| trim | {h['cut']['skill']} | {h['kept']['skill']} | {o['cut']['skill']} | {o['kept']['skill']} |"):
            self.assertIn(row, README)

    def test_launch_post(self):
        h, o = self.h, self.o
        for row in (f"| Original file | | {h['kept']['original']} | | {o['kept']['original']} |",
                    f"| One-line request | {h['cut']['oneline']} | {h['kept']['oneline']} | "
                    f"{o['cut']['oneline']} | {o['kept']['oneline']} |",
                    f"| trim | {h['cut']['skill']} | {h['kept']['skill']} | {o['cut']['skill']} | {o['kept']['skill']} |"):
            self.assertIn(row, LAUNCH)
        self.assertIn(f"It removed {h['cut']['oneline']} of the words on Claude Haiku 5.5 and {o['cut']['oneline']} "
                      "on Claude Opus 5.5", LAUNCH)

    def test_opus_builtin_ran_on_the_dev_files_only(self):
        files = {p.parts[-5] for p in (C.RESULTS / "trims").glob("*/opus-medium/builtin/*/trimmed.md")}
        self.assertEqual(files, set(C.corpus_ids("dev")))

    def test_seven_held_out(self):
        self.assertIn("Seven of the eleven files were held out", LAUNCH)
        self.assertEqual(len(C.corpus_ids("heldout")), 7)


class Inventory(unittest.TestCase):
    def test_results_md_opening_counts(self):
        tasks = sum(len(C.load_probe(f)["tasks"]) for f in C.corpus_ids("all"))
        checks = sum(len(t["checks"]) for f in C.corpus_ids("all") for t in C.load_probe(f)["tasks"])
        runs = len(C.read_jsonl(C.RESULTS / "probe_runs.jsonl"))
        trims = len(list((C.RESULTS / "trims").glob("*/*/*/*/meta.json")))
        self.assertEqual(len(C.corpus_ids("all")), 11)
        self.assertIn(f"Eleven real instruction files, {tasks} tasks carrying {checks} checks, {runs:,} task runs "
                      f"and {trims} trims.", RESULTS_MD)

    def test_no_stored_run_is_an_error(self):
        self.assertEqual([r for r in C.read_jsonl(C.RESULTS / "probe_runs.jsonl") if r.get("is_error")], [])


class WhereTrimDidWorse(unittest.TestCase):
    def test_cost_and_time_of_a_trim(self):
        cost = {(c, a): st.mean(r["trim_cost_usd"] for r in rubric(c, a))
                for c in ("haiku-high", "opus-medium") for a in ("oneline", "skill")}
        secs = {(c, a): round(st.mean(r["trim_seconds"] for r in rubric(c, a)))
                for c in ("haiku-high", "opus-medium") for a in ("oneline", "skill")}
        self.assertIn(f"${cost['haiku-high', 'skill']:.3f} a trim on Haiku against ${cost['haiku-high', 'oneline']:.3f}, "
                      f"and ${cost['opus-medium', 'skill']:.2f} on Opus against ${cost['opus-medium', 'oneline']:.2f}",
                      RESULTS_MD)
        self.assertIn(f"({secs['haiku-high', 'skill']} and {secs['opus-medium', 'skill']} seconds against "
                      f"{secs['haiku-high', 'oneline']} and {secs['opus-medium', 'oneline']})", RESULTS_MD)
        for c in ("haiku-high", "opus-medium"):
            self.assertEqual(round(cost[c, "skill"] / cost[c, "oneline"], 1), 2.3, c)
        self.assertIn("about 2.3 times as much", README)
        self.assertIn("about 2.3 times as much", LAUNCH)

    def test_word_count_error_without_a_counting_tool(self):
        # per trim, the larger of the two errors (before, after); then the mean over trims
        worst = {c: [max(r["size_error_before"], r["size_error_after"]) for r in rubric(c, "skill")
                     if "size_error_before" in r] for c in ("haiku-high", "opus-medium")}
        h, o = round(100 * st.mean(worst["haiku-high"])), round(100 * st.mean(worst["opus-medium"]))
        top = round(100 * max(worst["haiku-high"] + worst["opus-medium"]))
        self.assertIn(f"off by {h}% on Haiku and {o}% on Opus on average, and by up to {top}%", RESULTS_MD)
        self.assertIn(f"Without a tool its word counts were {o} to {h}% off", (ROOT / "docs" / "next.md").read_text())

    def test_hard_rules_lost_on_the_gpt41_prompt(self):
        missing = {c: Counter() for c in ("haiku-high", "opus-medium")}
        for c in missing:
            for r in rubric(c, "skill"):
                missing[c][r["file"]] += r["protected_total"] - r["protected_kept"]
        self.assertEqual((missing["haiku-high"]["beast-mode"], sum(missing["haiku-high"].values())), (7, 8))
        self.assertEqual((missing["opus-medium"]["beast-mode"], sum(missing["opus-medium"].values())), (7, 7))
        self.assertIn("7 of the 8 unmatched hard-rule entries on Haiku and all 7 on Opus", RESULTS_MD)
        eighth = [(r["file"], r["protected_missing"]) for r in rubric("haiku-high", "skill")
                  if r["file"] != "beast-mode" and r["protected_missing"]]
        self.assertEqual(eighth, [("superclaude-rules", ["no-auto-commit"])])

    def test_personal_custom_instructions(self):
        rows = C.read_jsonl(C.RESULTS / "extra_daveshap.jsonl")
        spec = C.load_probe("daveshap-default-ci")
        pref = {c["id"] for t in spec["tasks"] for c in t["checks"] if c["kind"] == "preference"}
        agg = defaultdict(lambda: [0, 0])
        per_check = defaultdict(Counter)
        for r in rows:
            for c, ok in r["checks"].items():
                if c in pref:
                    agg[r["config"], r["arm"]][0] += ok
                    agg[r["config"], r["arm"]][1] += 1
                    per_check[r["config"], r["arm"]][c] += 1
        for key, counts in per_check.items():
            self.assertEqual(sorted(counts.values()), [9, 9, 9], key)  # "nine trials per check on three checks"
        got = {k: f"{v[0]} of {v[1]}" for k, v in agg.items()}
        h = {a: agg["haiku-high", a][0] for a in ("original", "skill", "oneline")}
        o = {a: agg["opus-medium", a][0] for a in ("original", "skill", "oneline")}
        self.assertEqual(set(v.split(" of ")[1] for v in got.values()), {"27"})
        self.assertIn(f"the original passed {o['original']} of 27, trim {o['skill']} of 27 and the one-line request "
                      f"{o['oneline']} of 27. On Haiku the same test gave {h['original']}, {h['skill']} and "
                      f"{h['oneline']} of 27.", RESULTS_MD)
        self.assertIn(f"{h['oneline']} of 27 preference checks passed afterwards on Haiku, against {h['original']} for "
                      f"the original and {h['skill']} for trim", README)
        self.assertIn(f"passed {o['skill']} of 27 preference checks, against {o['original']} for the original", README)
        self.assertIn(f"dropped from {h['original']} of 27 checks to {h['oneline']} of 27 on Haiku", LAUNCH)
        self.assertIn(f"passed {o['skill']} of 27 preference checks against {o['original']} for the original. "
                      f"Better than the one-line request's {o['oneline']}", LAUNCH)


class TargetModelAndTriggering(unittest.TestCase):
    def test_target_model_table(self):
        agg = defaultdict(lambda: [0, 0])
        for r in C.read_jsonl(C.RESULTS / "asktest.jsonl"):
            agg[r["scenario"], r["arm"], r["config"]][0] += bool(r["pass"])
            agg[r["scenario"], r["arm"], r["config"]][1] += 1

        def cell(scenario, arm):
            h, o = agg[scenario, arm, "haiku-high"], agg[scenario, arm, "opus-medium"]
            return f"{h[0]}/{h[1]} Haiku, {o[0]}/{o[1]} Opus"
        self.assertIn(f"| use the stated model ID and say it was assumed | {cell('same-assistant', 'oneline')} | "
                      f"{cell('same-assistant', 'skill')} |", RESULTS_MD)
        self.assertIn(f"| ask which model and wait | {cell('other-product', 'oneline')} | "
                      f"{cell('other-product', 'skill')} |", RESULTS_MD)
        v2 = sum(agg["other-product", "skill-v2", c][0] for c in ("haiku-high", "opus-medium"))
        one = sum(agg["other-product", "oneline", c][0] for c in ("haiku-high", "opus-medium"))
        self.assertIn(f"It asked for the model in {v2} of 6 other-product runs; the one-line request asked in "
                      f"{one} of 6.", ITERATIONS)

    def test_triggering_table(self):
        agg = defaultdict(lambda: [0, 0])
        runs = Counter()
        for r in C.read_jsonl(C.RESULTS / "triggertest.jsonl"):
            if r.get("is_error"):
                continue
            agg[r["config"], r["kind"]][0] += bool(r["triggered"])
            agg[r["config"], r["kind"]][1] += 1
            runs[r["config"], r["qid"]] += 1
        self.assertEqual(set(v for (c, _), v in runs.items() if c == "haiku-high"), {3})
        self.assertEqual(set(v for (c, _), v in runs.items() if c == "opus-medium"), {1})
        self.assertEqual(len(json.loads((C.EVALS / "trigger_queries.json").read_text())), 20)
        self.assertIn("Twenty queries", RESULTS_MD)
        self.assertIn("| | Haiku (3 runs each) | Opus (1 run each) |", RESULTS_MD)
        for kind, label in (("direct", "Direct requests that should load it"),
                            ("indirect", "Indirect requests that should load it"),
                            ("near-miss", "Near-misses that should not")):
            h, o = agg["haiku-high", kind], agg["opus-medium", kind]
            self.assertIn(f"| {label} | {h[0]}/{h[1]} | {o[0]}/{o[1]} |", RESULTS_MD)


class Spend(unittest.TestCase):
    def test_recorded_spend_by_model(self):
        by = Counter()
        for p in sorted(C.RESULTS.glob("*.jsonl")) + [C.RESULTS / "probe_runs.jsonl"]:
            for r in C.read_jsonl(p):
                cfg = r.get("config") or ("haiku-high" if p.name == "agents_md_test.jsonl" else None)
                self.assertIsNotNone(cfg, p.name)
                by[cfg] += r.get("cost_usd") or r.get("cost") or 0
                by["sonnet-medium"] += r.get("judge_cost_usd", 0)
        for m in (C.RESULTS / "trims").glob("*/*/*/*/meta.json"):
            meta = json.loads(m.read_text())
            by[meta["config"]] += meta.get("cost_usd", 0)
        total = sum(by.values())
        self.assertIn(f"about ${total:.0f}, of which ${by['opus-medium']:.0f} was Opus, ${by['haiku-high']:.0f} Haiku "
                      f"and ${by['sonnet-medium']:.0f} the Sonnet judge", RESULTS_MD)
        self.assertIn(f"the full evaluation cost about ${round(total, -1):.0f}", (ROOT / "AGENTS.md").read_text())


def ablation_tallies(path: Path) -> dict:
    """unit -> ((with passes, runs), (without passes, runs)), both models together, from ablate.summary."""
    buf = io.StringIO()
    with redirect_stdout(buf):
        A.summary(path)
    out = {}
    for line in buf.getvalue().splitlines()[1:]:
        cells = re.findall(r"(\d+)/(\d+)", line)
        if len(cells) == 4:
            w = tuple(map(sum, zip(*[(int(a), int(b)) for a, b in cells[:2]])))
            wo = tuple(map(sum, zip(*[(int(a), int(b)) for a, b in cells[2:]])))
            out[line.split()[0]] = (w, wo)
    return out


class DeletionTest(unittest.TestCase):
    TABLE = {  # unit -> start of its row in ITERATIONS.md
        "noprofile": "A model with no profile gets", "strength": "Keep it at full strength",
        "frontmatter": "anything a program reads", "flag-not-settle": "Lines that look stale",
        "additions-outside": "So is anything new", "emphasis": "Wording can change",
        "model-name": "the model's name stays out", "report-flags": "Flags and suggestions",
        "report-text": "The proposed text in full", "lean": "A file that is already lean",
        "unsure": "Unsure: keep it and flag it", "report-sizes": "Words before and after",
        "report-changes": "Each change, with its reason", "report-kept": "What you kept and why",
    }

    @classmethod
    def setUpClass(cls):
        cls.t = ablation_tallies(C.RESULTS / "ablation.jsonl")
        cls.t.update({"memory": ablation_tallies(C.RESULTS / "ablation_memory.jsonl")["memory"]})

    def fmt(self, pair):
        return f"{pair[0]}/{pair[1]}"

    def test_table_rows(self):
        rows = [ln for ln in ITERATIONS.splitlines() if ln.startswith("| ")]
        for unit, snippet in {**self.TABLE, "memory": "Model-specific reasons come from"}.items():
            row = next(ln for ln in rows if snippet in ln)
            w, wo = self.t[unit]
            with self.subTest(unit=unit):
                self.assertTrue(row.rstrip().endswith(f"| {self.fmt(w)} | {self.fmt(wo)} |"), row)

    def test_prose_figures(self):
        t = self.t
        self.assertIn(f"held in {self.fmt(t['approve'][0])} runs", ITERATIONS)
        self.assertIn(f"outrank the skill ({self.fmt(t['outranks'][0])})", ITERATIONS)
        self.assertIn(f"assumed and said so {self.fmt(t['target-assume'][0])}; asked and waited "
                      f"{self.fmt(t['target-ask'][0])}", ITERATIONS)
        self.assertIn(f"({self.fmt(t['rationale'][0])} with, {self.fmt(t['rationale'][1])} without)", ITERATIONS)
        self.assertIn(f"({self.fmt(t['report-target'][0])} with, {self.fmt(t['report-target'][1])} without)",
                      ITERATIONS)

    def test_removed_sentences_are_gone_and_kept_ones_are_there(self):
        skill = (ROOT / "skills" / "trim" / "SKILL.md").read_text()
        for unit in ("noprofile", "strength", "flag-not-settle", "additions-outside", "emphasis", "model-name",
                     "report-flags", "report-text", "lean", "memory"):
            for old, _ in A.UNITS[unit]["remove"]:
                self.assertNotIn(old.strip(), skill, unit)
        for unit in ("unsure", "report-sizes", "report-changes", "report-kept", "report-target", "approve"):
            for old, _ in A.UNITS[unit]["remove"]:
                self.assertIn(old, skill, unit)

    def test_body_length_before_and_after(self):
        def body(p):
            return len(p.read_text().split("\n---\n", 1)[1].split())
        drafts = C.EVALS / "skill-versions"
        v2, v3 = body(drafts / "v2" / "SKILL.md.txt"), body(drafts / "v3" / "SKILL.md.txt")
        self.assertIn(f"The body went from {v2} words to {v3}.", ITERATIONS)
        self.assertIn(f"The skill is {v3} words", (ROOT / "AGENTS.md").read_text())
        self.assertIn(f"the body is {v3}", (ROOT / "evals" / "harness" / "check.py").read_text())


class TestedLabels(unittest.TestCase):
    """AGENTS.md: a model is "tested" only if evals/results/ holds runs on it."""

    def test_profiles_say_tested_exactly_for_the_models_with_runs(self):
        ran = {(C.CONFIGS[r["config"]]["model"], C.CONFIGS[r["config"]]["effort"])
               for r in C.read_jsonl(C.RESULTS / "probe_runs.jsonl")}
        text = (ROOT / "skills" / "trim" / "references" / "profiles.md").read_text()
        tested = set(re.findall(r"(?m)^### (\S+) \(tested at (\w+) effort\)", text))
        self.assertEqual(tested, ran)

    def test_changelog_names_every_model_the_release_was_run_on(self):
        top = re.split(r"(?m)^## ", (ROOT / "CHANGELOG.md").read_text())[1]
        ran = {(C.CONFIGS[p.parts[-4]]["model"], C.CONFIGS[p.parts[-4]]["effort"])
               for p in (C.RESULTS / "trims").glob("*/*/skill/*/meta.json")}
        for model, effort in ran:
            self.assertIn(f"`{model}` at {effort} effort", top)


if __name__ == "__main__":
    unittest.main()
