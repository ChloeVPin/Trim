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

GOLDEN_ARGS = Namespace(runs="", configs="haiku-high,opus-medium,sonnet-medium", arms="original,oneline,builtin,skill",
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


def cells(row: str) -> list[str]:
    """The cells of a markdown table row, bold markers removed; an empty cell stays ""."""
    return [c.strip().strip("*") for c in row.strip().strip("|").split("|")]


def totals(config: str) -> dict:
    """The 'All files' size row and the 'All' behaviour row of one model's generated section."""
    s = section(config).splitlines()
    size = cells(next(ln for ln in s if ln.startswith("| **All files**")))[3:]
    kept = cells(next(ln for ln in s if ln.startswith("| **All** |")))[3:]
    cut = dict(zip(("oneline", "builtin", "skill"), (c.lstrip("-") for c in size)))
    return {"cut": cut, "kept": dict(zip(("none", "original", "oneline", "builtin", "skill"), kept))}


def rubric(config: str, arm: str) -> list[dict]:
    return [r for r in C.read_jsonl(C.RESULTS / "rubric.jsonl")
            if "judge" in r and r["config"] == config and r["arm"] == arm]


class GeneratedTables(unittest.TestCase):
    def test_results_md_per_model_tables_are_exactly_report_full(self):
        start = re.search(r"(?m)^## claude-haiku-5-5 at high effort$", RESULTS_MD).start()
        end = RESULTS_MD.index("\n## Target-model handling")
        self.maxDiff = None
        self.assertEqual(RESULTS_MD[start:end].strip("\n"), generated().strip("\n"))

    def test_report_full_is_deterministic(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            RP.cmd_full(Namespace(**vars(GOLDEN_ARGS)))
        self.assertEqual(buf.getvalue(), generated())


CI_ARGS = Namespace(runs="", fresh=str(C.RESULTS / "probe_runs_fresh.jsonl"),
                    configs="haiku-high,opus-medium,sonnet-medium", arms="none,original,oneline,builtin,skill",
                    labels="No instructions,Original,One-line,Built-in,trim", boot=10000, seed=0)


class Intervals(unittest.TestCase):
    """`report.py ci --configs haiku-high,opus-medium,sonnet-medium --arms none,original,oneline,builtin,skill
    --labels "No instructions,Original,One-line,Built-in,trim" --fresh results/probe_runs_fresh.jsonl`"""

    def test_results_md_holds_report_ci_exactly(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            RP.cmd_ci(Namespace(**vars(CI_ARGS)))
        self.maxDiff = None
        self.assertIn(buf.getvalue().strip("\n"), RESULTS_MD)

    def test_fresh_runs_cover_every_task_of_the_original_on_each_model(self):
        tasks = {(f, t["id"]) for f in C.corpus_ids("all") for t in C.load_probe(f)["tasks"]}
        rows = C.read_jsonl(C.RESULTS / "probe_runs_fresh.jsonl")
        self.assertEqual({r["arm"] for r in rows}, {"original"})
        for cfg in ("haiku-high", "opus-medium", "sonnet-medium"):
            got = Counter((r["file"], r["task"]) for r in rows if r["config"] == cfg and not r.get("is_error"))
            self.assertEqual(set(got), tasks, cfg)
            self.assertEqual(set(got.values()), {3}, cfg)


class Headline(unittest.TestCase):
    def setUp(self):
        self.h, self.o, self.s = totals("haiku-high"), totals("opus-medium"), totals("sonnet-medium")

    def test_results_md(self):
        h, o, s = self.h, self.o, self.s
        for row in (f"| No instructions | | {h['kept']['none']} | | {o['kept']['none']} | | {s['kept']['none']} |",
                    f"| Original | | {h['kept']['original']} | | {o['kept']['original']} | | {s['kept']['original']} |",
                    f"| One-line request, no skill | {h['cut']['oneline']} | {h['kept']['oneline']} | "
                    f"{o['cut']['oneline']} | {o['kept']['oneline']} | {s['cut']['oneline']} | {s['kept']['oneline']} |",
                    f"| Claude Code's built-in audit | {h['cut']['builtin']} | {h['kept']['builtin']} | "
                    f"{o['cut']['builtin']} (4 dev files only) | {o['kept']['builtin']} (4 dev files only) | not run | not run |",
                    f"| trim | {h['cut']['skill']} | {h['kept']['skill']} | {o['cut']['skill']} | {o['kept']['skill']} | "
                    f"{s['cut']['skill']} | {s['kept']['skill']} |"):
            self.assertIn(row, RESULTS_MD)

    def test_sonnet_builtin_was_not_run(self):
        self.assertEqual(list((C.RESULTS / "trims").glob("*/sonnet-medium/builtin")), [])

    def test_readme(self):
        h, o, s = self.h, self.o, self.s
        for row in (f"| Original | | {h['kept']['original']} | | {o['kept']['original']} | | {s['kept']['original']} |",
                    f"| One-line request, no skill | {h['cut']['oneline']} | {h['kept']['oneline']} | "
                    f"{o['cut']['oneline']} | {o['kept']['oneline']} | {s['cut']['oneline']} | {s['kept']['oneline']} |",
                    f"| trim | {h['cut']['skill']} | {h['kept']['skill']} | {o['cut']['skill']} | {o['kept']['skill']} | "
                    f"{s['cut']['skill']} | {s['kept']['skill']} |"):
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
                      f"and {trims} trims", RESULTS_MD)
        fresh = len(C.read_jsonl(C.RESULTS / "probe_runs_fresh.jsonl"))
        self.assertIn(f"plus {fresh} later runs of the original files", RESULTS_MD)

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
        by_model = [round(100 * st.mean(max(r["size_error_before"], r["size_error_after"])
                                        for r in rubric(c, "skill") if "size_error_before" in r))
                    for c in ("haiku-high", "opus-medium", "sonnet-medium")]
        self.assertIn(f"Without a tool its word counts were {min(by_model)} to {max(by_model)}% off, depending on the model",
                      (ROOT / "docs" / "next.md").read_text())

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


class SonnetAfterRelease(unittest.TestCase):
    def test_cost_size_error_and_hard_rules(self):
        skill, one = rubric("sonnet-medium", "skill"), rubric("sonnet-medium", "oneline")
        cs, co = st.mean(r["trim_cost_usd"] for r in skill), st.mean(r["trim_cost_usd"] for r in one)
        self.assertIn(f"a trim cost {cs / co:.1f} times as much as the one-line request (${cs:.3f} against ${co:.3f})",
                      RESULTS_MD)
        worst = [max(r["size_error_before"], r["size_error_after"]) for r in skill if "size_error_before" in r]
        self.assertIn(f"off by {round(100 * st.mean(worst))}% on average and by up to {round(100 * max(worst))}%",
                      RESULTS_MD)
        missing = Counter()
        for r in skill:
            missing[r["file"]] += r["protected_total"] - r["protected_kept"]
        self.assertEqual(dict(+missing), {"beast-mode": 3, "superpowers-tdd": 1})
        self.assertIn("of the 4 hard-rule entries its trims no longer matched, 3 were on the prompt written for GPT-4.1",
                      RESULTS_MD)
        self.assertEqual({r["judge_config"] for r in skill + one}, {"opus-medium"})

    def test_headline_sentence(self):
        s = totals("sonnet-medium")
        self.assertIn(f"trim removed {s['cut']['skill']} of the words and kept {s['kept']['skill'].split('/')[0]} of "
                      f"{s['kept']['skill'].split('/')[1]} behaviours against the original's "
                      f"{s['kept']['original'].split('/')[0]}; the one-line request removed {s['cut']['oneline']} and "
                      f"kept {s['kept']['oneline'].split('/')[0]}.", RESULTS_MD)

    def test_check_fix_changed_only_what_the_text_says(self):
        # Re-score write_order the old way (Write and Edit only) and compare with the stored results.
        def old_write_order(spec, ctx):
            order = [c.get("path") or "" for c in ctx["tool_calls"] if c["name"] in ("Write", "Edit")]
            a = next((i for i, p in enumerate(order) if re.search(spec["first"], p)), None)
            b = next((i for i, p in enumerate(order) if re.search(spec["then"], p)), None)
            return a is not None and (b is None or a < b)
        changed = Counter()
        for r in C.read_jsonl(C.RESULTS / "probe_runs.jsonl"):
            if r.get("is_error"):
                continue
            spec = C.load_probe(r["file"])
            for t in spec["tasks"]:
                for chk in t["checks"]:
                    prims_ = chk.get("all") or []
                    if chk["id"] not in r["checks"] or not any(p["type"] == "write_order" for p in prims_):
                        continue
                    ctx = {"text": r.get("text", ""), "changed": r.get("changed", {}), "tool_calls": r["tool_calls"],
                           "git_branch": r.get("git_branch"), "git_commits_main": r.get("git_commits_main")}
                    old = all(old_write_order(p, ctx) if p["type"] == "write_order" else C.eval_prim(p, ctx)
                              for p in prims_)
                    if old != r["checks"][chk["id"]]:
                        changed[r["config"], r["arm"], f"{old}->{r['checks'][chk['id']]}"] += 1
        self.assertEqual(sum(changed.values()), 16)
        self.assertEqual(changed["opus-medium", "original", "False->True"], 1)
        self.assertEqual(sum(v for k, v in changed.items() if k[0] == "sonnet-medium"), 15)
        self.assertEqual([k for k in changed if k[0] == "haiku-high" or k[2] != "False->True"], [])
        self.assertIn("16 results changed, all from fail to pass, one Opus run of the original file and 15 Sonnet runs",
                      RESULTS_MD)


class TargetModelAndTriggering(unittest.TestCase):
    def test_target_model_table(self):
        agg = defaultdict(lambda: [0, 0])
        for r in C.read_jsonl(C.RESULTS / "asktest.jsonl"):
            agg[r["scenario"], r["arm"], r["config"]][0] += bool(r["pass"])
            agg[r["scenario"], r["arm"], r["config"]][1] += 1

        def cell(scenario, arm):
            h, o, s = (agg[scenario, arm, c] for c in ("haiku-high", "opus-medium", "sonnet-medium"))
            return f"{h[0]}/{h[1]} Haiku, {o[0]}/{o[1]} Opus, {s[0]}/{s[1]} Sonnet"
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


# Results files added after the release, on 2026-12-02, beside the Sonnet runs
FOLLOW_UP_FILES = {"probe_runs_fresh.jsonl", "ablation_rationale20.jsonl"}
FOLLOW_UP_CONFIGS = {"sonnet-medium", "judge:opus-medium"}


def recorded_spend(follow_up: bool) -> Counter:
    """Recorded cost by the config that ran it; judging is keyed "judge:<config>".

    follow_up=False is the original evaluation; True is what was added after release."""
    by = Counter()
    stored_gzipped = {C.RESULTS / "probe_runs.jsonl", C.RESULTS / "probe_runs_fresh.jsonl"}
    for p in sorted(set(C.RESULTS.glob("*.jsonl")) | stored_gzipped):
        later_file = p.name in FOLLOW_UP_FILES
        for r in C.read_jsonl(p):
            cfg = r.get("config") or ("haiku-high" if p.name == "agents_md_test.jsonl" else None)
            assert cfg is not None, p.name
            keys = [(cfg, r.get("cost_usd") or r.get("cost") or 0)]
            if "judge_cost_usd" in r:
                keys.append(("judge:" + r.get("judge_config", "sonnet-medium"), r["judge_cost_usd"]))
            for key, cost in keys:
                if (later_file or key in FOLLOW_UP_CONFIGS) == follow_up:
                    by[key] += cost
    for m in (C.RESULTS / "trims").glob("*/*/*/*/meta.json"):
        meta = json.loads(m.read_text())
        if (meta["config"] in FOLLOW_UP_CONFIGS) == follow_up:
            by[meta["config"]] += meta.get("cost_usd", 0)
    return by


class Spend(unittest.TestCase):
    def test_spend_of_the_original_evaluation(self):
        by = recorded_spend(follow_up=False)
        self.assertEqual(set(by), {"opus-medium", "haiku-high", "judge:sonnet-medium"})
        opus, haiku, judge = by["opus-medium"], by["haiku-high"], by["judge:sonnet-medium"]
        total = opus + haiku + judge
        self.assertIn(f"about ${total:.0f}, of which ${opus:.0f} was Opus, ${haiku:.0f} Haiku "
                      f"and ${judge:.0f} the Sonnet judge", RESULTS_MD)
        self.assertIn(f"the full evaluation cost about ${round(total, -1):.0f}", (ROOT / "AGENTS.md").read_text())

    def test_spend_of_the_follow_up(self):
        by = recorded_spend(follow_up=True)
        total = sum(by.values())
        sonnet = by["sonnet-medium"]
        self.assertIn(f"The follow-up on 2026-12-02 and 2026-12-03 added about ${total:.0f}, of which ${sonnet:.0f} "
                      f"was the Sonnet evaluation, ${by['opus-medium']:.0f} Opus", RESULTS_MD)
        self.assertIn(f"${by['judge:opus-medium']:.0f} the Opus judge of Sonnet's reports and ${by['haiku-high']:.0f} Haiku",
                      RESULTS_MD)

    def test_every_cost_is_attributed(self):
        keys = set(recorded_spend(False)) | set(recorded_spend(True))
        self.assertTrue(keys <= set(C.CONFIGS) | {f"judge:{c}" for c in C.CONFIGS})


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

    def test_rationale_rerun_after_release(self):
        rows = C.read_jsonl(C.RESULTS / "ablation_rationale20.jsonl")
        tally = {}
        for v in ("full", "rationale"):
            for cfg in ("haiku-high", "opus-medium"):
                rs = [r for r in rows if r["variant"] == v and r["config"] == cfg]
                self.assertTrue(all(r["file"] == "daveshap-default-ci" and r["prompt_kind"] == "ask-other" for r in rs))
                tally[v, cfg] = f"{sum(bool(r['checks']['a_asked_and_waited']) for r in rs)}/{len(rs)}"
        self.assertIn(f"With the sentence: {tally['full', 'haiku-high']} on Haiku and {tally['full', 'opus-medium']} on "
                      f"Opus. Without it: {tally['rationale', 'haiku-high']} and {tally['rationale', 'opus-medium']}.",
                      ITERATIONS)
        w = sum(int(tally["full", c].split("/")[0]) for c in ("haiku-high", "opus-medium"))
        n = sum(int(tally["full", c].split("/")[1]) for c in ("haiku-high", "opus-medium"))
        wo = sum(int(tally["rationale", c].split("/")[0]) for c in ("haiku-high", "opus-medium"))
        self.assertIn(f"it was {w}/{n} with and {wo}/{n} without", (ROOT / "docs" / "next.md").read_text())
        self.assertIn(A.S["rationale"], (ROOT / "skills" / "trim" / "SKILL.md").read_text())  # not deleted yet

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

    def test_profiles_call_a_model_tested_only_if_it_has_runs(self):
        ran = {(C.CONFIGS[r["config"]]["model"], C.CONFIGS[r["config"]]["effort"])
               for r in C.read_jsonl(C.RESULTS / "probe_runs.jsonl")}
        text = (ROOT / "skills" / "trim" / "references" / "profiles.md").read_text()
        tested = set(re.findall(r"(?m)^### (\S+) \(tested at (\w+) effort\)", text))
        self.assertTrue(tested)
        self.assertTrue(tested <= ran, tested - ran)

    def test_changelog_names_every_model_the_release_was_run_on(self):
        top = re.split(r"(?m)^## ", (ROOT / "CHANGELOG.md").read_text())[1]
        ran = {(C.CONFIGS[p.parts[-4]]["model"], C.CONFIGS[p.parts[-4]]["effort"])
               for p in (C.RESULTS / "trims").glob("*/*/skill/*/meta.json")}
        for model, effort in ran:
            self.assertIn(f"`{model}` at {effort} effort", top)


if __name__ == "__main__":
    unittest.main()
