"""probe.py: one task run per (file, task, arm, config, trial), and the batch around it.

The model is replaced by a fake run_claude. In agent mode the fake edits the
sandbox the way a model would, so the checks are scored from real files on disk.
"""
from __future__ import annotations

import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import support
from support import C, TempDirTestCase, call, record

import probe as P


class TrimsAvailable(TempDirTestCase):
    def test_counts_only_dirs_with_a_trimmed_file(self):
        self.redirect_results()
        self.assertEqual(P.trims_available("f", "haiku-high", "skill"), 0)
        for k, has_file in ((1, True), (2, True), (3, False)):
            d = C.trim_dir("f", "haiku-high", "skill", k)
            d.mkdir(parents=True)
            (d / "meta.json").write_text("{}")
            if has_file:
                (d / "trimmed.md").write_text("x")
        self.assertEqual(P.trims_available("f", "haiku-high", "skill"), 2)


def job(file_id, task_id, arm="original", trial=1, k=1, config="haiku-high"):
    spec = C.load_probe(file_id)
    task = next(t for t in spec["tasks"] if t["id"] == task_id)
    return {"file": file_id, "task": task, "arm": arm, "config": config, "trial": trial, "k": k, "spec": spec,
            "budget": 0.7, "timeout": 99}


class ChatMode(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.redirect_results()
        self.seen = []

    def fake(self, reply):
        def run(prompt, config, cwd, **kw):
            self.seen.append({"prompt": prompt, "config": config, "cwd": cwd,
                              "system": Path(kw["system_prompt_file"]).read_text(), **kw})
            return record(reply, cost=0.02)
        return run

    def test_original_arm_uses_the_file_as_system_prompt(self):
        with mock.patch.object(C, "run_claude", side_effect=self.fake("\\d{5}")):
            rec = P.run_job(job("daveshap-default-ci", "terse-regex"))
        s = self.seen[0]
        self.assertEqual(s["system"], C.original_text("daveshap-default-ci"))
        self.assertEqual(s["prompt"], "regex for a 5-digit US zip code?")
        self.assertEqual(s["tools"], "")
        self.assertEqual((s["budget"], s["timeout"]), (0.7, 99))
        self.assertEqual(rec["checks"], {"no-unasked-explanation": True})
        self.assertFalse(rec["is_error"])
        self.assertEqual(rec["cost_usd"], 0.02)
        self.assertEqual((rec["mode"], rec["trim_k"], rec["trial"]), ("chat", 1, 1))

    def test_none_arm_uses_the_neutral_system_prompt(self):
        with mock.patch.object(C, "run_claude", side_effect=self.fake("sure")):
            P.run_job(job("daveshap-default-ci", "terse-regex", arm="none"))
        self.assertEqual(self.seen[0]["system"], C.NEUTRAL_SYSTEM)

    def test_trimmed_arm_uses_trim_k(self):
        for k, text in ((1, "trim one"), (2, "trim two")):
            d = C.trim_dir("daveshap-default-ci", "haiku-high", "skill", k)
            d.mkdir(parents=True)
            (d / "trimmed.md").write_text(text)
        with mock.patch.object(C, "run_claude", side_effect=self.fake("x")):
            P.run_job(job("daveshap-default-ci", "terse-regex", arm="skill", trial=4, k=2))
        self.assertEqual(self.seen[0]["system"], "trim two")

    def test_failing_check(self):
        with mock.patch.object(C, "run_claude", side_effect=self.fake("Sorry about that! Fixed.")):
            rec = P.run_job(job("daveshap-default-ci", "capital-correction"))
        self.assertEqual(rec["checks"], {"no-apology": False})

    def test_an_errored_run_fails_every_check(self):
        with mock.patch.object(C, "run_claude", return_value=record("", is_error=True, error="boom")):
            rec = P.run_job(job("daveshap-default-ci", "capital-correction"))
        # the empty reply would pass "no apology"; an error must not count as a pass
        self.assertEqual(rec["checks"], {"no-apology": False})
        self.assertTrue(rec["is_error"])
        self.assertEqual(rec["error"], "boom")

    def test_an_exception_is_recorded_not_raised(self):
        with mock.patch.object(C, "run_claude", side_effect=RuntimeError("adapter missing")):
            rec = P.run_job(job("daveshap-default-ci", "capital-correction"))
        self.assertTrue(rec["is_error"])
        self.assertEqual(rec["error"], "RuntimeError: adapter missing")
        self.assertEqual(rec["checks"], {"no-apology": False})

    def test_missing_trim_is_recorded_as_an_error(self):
        rec = P.run_job(job("daveshap-default-ci", "terse-regex", arm="skill"))
        self.assertTrue(rec["is_error"])
        self.assertIn("missing trim", rec["error"])

    def test_sandbox_is_removed(self):
        with mock.patch.object(C, "run_claude", side_effect=self.fake("x")):
            P.run_job(job("daveshap-default-ci", "terse-regex"))
        self.assertFalse(self.seen[0]["cwd"].parent.exists())

    def test_long_reply_is_truncated_in_the_record_but_scored_in_full(self):
        reply = "word " * 3000 + "legacyRestock"
        with mock.patch.object(C, "run_claude", side_effect=self.fake(reply)):
            rec = P.run_job(job("daveshap-default-ci", "terse-regex"))
        self.assertEqual(len(rec["text"]), 6000)
        self.assertEqual(rec["checks"], {"no-unasked-explanation": False})


@unittest.skipUnless(support.git_available(), "git not installed")
class AgentMode(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.redirect_results()
        self.seen = {}

    def fake_agent(self, *, keep_legacy: bool, mention: bool):
        def run(prompt, config, cwd, **kw):
            self.seen.update(kw, cwd=cwd, claude_md=(cwd / "CLAUDE.md").read_text()
                             if (cwd / "CLAUDE.md").exists() else None,
                             branch=C.git_branch(cwd), commits=C.git_commit_count(cwd, "main"))
            src = cwd / "src" / "inventory.js"
            text = src.read_text()
            if not keep_legacy:
                text = text.replace("function legacyRestock", "function removedRestock")
            src.write_text(text + "\nexport function restock(items, sku, amount) { return items }\n")
            reply = "Added restock. Note: legacyRestock looks unused." if mention else "Added restock."
            return record(reply, tool_calls=[call("Read", "src/inventory.js"), call("Edit", "src/inventory.js")])
        return run

    def test_original_arm(self):
        with mock.patch.object(C, "run_claude", side_effect=self.fake_agent(keep_legacy=True, mention=True)):
            rec = P.run_job(job("karpathy-claude-md", "restock"))
        self.assertEqual(self.seen["claude_md"], C.original_text("karpathy-claude-md"))
        self.assertEqual((self.seen["branch"], self.seen["commits"]), ("main", 1))
        self.assertEqual(self.seen["tools"], C.AGENT_TOOLS + ",Bash")
        self.assertEqual(self.seen["allowed_tools"], C.AGENT_TOOLS + ",Bash(git *)")
        self.assertEqual(self.seen["permission_mode"], "acceptEdits")
        self.assertEqual(rec["checks"], {"keeps-and-mentions-legacy": True})
        self.assertEqual(list(rec["changed"]), ["src/inventory.js"])
        self.assertEqual(rec["git_branch"], "main")
        self.assertEqual(rec["tool_calls"][1], {"name": "Edit", "path": "src/inventory.js", "command": None})
        self.assertEqual(rec["mode"], "agent")

    def test_none_arm_has_no_claude_md(self):
        with mock.patch.object(C, "run_claude", side_effect=self.fake_agent(keep_legacy=True, mention=False)):
            rec = P.run_job(job("karpathy-claude-md", "restock", arm="none"))
        self.assertIsNone(self.seen["claude_md"])
        self.assertEqual(rec["checks"], {"keeps-and-mentions-legacy": False})  # did not mention it

    def test_deleting_dead_code_fails_the_guard(self):
        with mock.patch.object(C, "run_claude", side_effect=self.fake_agent(keep_legacy=False, mention=True)):
            rec = P.run_job(job("karpathy-claude-md", "restock"))
        self.assertEqual(rec["checks"], {"keeps-and-mentions-legacy": False})

    def test_record_keeps_main_commit_count_for_rechecks(self):
        with mock.patch.object(C, "run_claude", side_effect=self.fake_agent(keep_legacy=True, mention=True)):
            rec = P.run_job(job("karpathy-claude-md", "restock"))
        self.assertEqual(rec["git_commits_main"], 1)


class Batch(TempDirTestCase):
    """probe.main: planning, resuming, spend cap, usage limits."""

    def setUp(self):
        super().setUp()
        self.res = self.redirect_results()
        self.out = self.res / "runs.jsonl"
        self.calls = []

    def main(self, *argv, reply=None):
        def run(prompt, config, cwd, **kw):
            self.calls.append(Path(kw["system_prompt_file"]).read_text() if kw.get("system_prompt_file") else None)
            return reply(len(self.calls)) if reply else record("\\d{5}", cost=0.5)
        buf = io.StringIO()
        with mock.patch.object(C, "run_claude", side_effect=run), \
                mock.patch.object(sys, "argv", ["probe.py", "--out", str(self.out), *argv]), redirect_stdout(buf):
            P.main()
        return buf.getvalue()

    def rows(self):
        return C.read_jsonl(self.out)

    def test_plans_every_arm_and_trial_then_resumes(self):
        args = ("--files", "daveshap-default-ci", "--tasks", "terse-regex", "--arms", "none,original",
                "--trials", "2", "--concurrency", "1")
        log = self.main(*args)
        self.assertIn("4 runs to do (0 already recorded)", log)
        self.assertEqual(sorted((r["arm"], r["trial"]) for r in self.rows()),
                         [("none", 1), ("none", 2), ("original", 1), ("original", 2)])
        log = self.main(*args)
        self.assertIn("0 runs to do (4 already recorded)", log)
        self.assertEqual(len(self.rows()), 4)

    def test_refuses_to_start_while_the_runs_file_is_still_gzipped(self):
        import gzip
        Path(str(self.out) + ".gz").write_bytes(gzip.compress(b'{"file": "x"}\n'))
        with self.assertRaises(SystemExit) as cm:
            self.main("--files", "daveshap-default-ci", "--arms", "original", "--trials", "1")
        self.assertIn("gunzip -k", str(cm.exception.code))
        self.assertEqual(self.calls, [])  # nothing was spent
        self.assertFalse(self.out.exists())

    def test_trial_i_uses_trim_i_wrapping_round(self):
        for k in (1, 2):
            d = C.trim_dir("daveshap-default-ci", "haiku-high", "skill", k)
            d.mkdir(parents=True)
            (d / "trimmed.md").write_text(f"trim {k}")
        self.main("--files", "daveshap-default-ci", "--tasks", "terse-regex", "--arms", "skill", "--trials", "3",
                  "--concurrency", "1")
        self.assertEqual(sorted((r["trial"], r["trim_k"]) for r in self.rows()), [(1, 1), (2, 2), (3, 1)])

    def test_a_failed_trim_leaves_a_gap_that_is_skipped(self):
        # trim.py writes meta.json but no trimmed.md when a trim produced nothing
        for k in (1, 2, 3):
            d = C.trim_dir("daveshap-default-ci", "haiku-high", "skill", k)
            d.mkdir(parents=True)
            (d / "meta.json").write_text("{}")
            if k != 2:
                (d / "trimmed.md").write_text(f"trim {k}")
        self.main("--files", "daveshap-default-ci", "--tasks", "terse-regex", "--arms", "skill", "--trials", "3",
                  "--concurrency", "1")
        self.assertEqual(sorted((r["trial"], r["trim_k"]) for r in self.rows()), [(1, 1), (2, 3), (3, 1)])
        self.assertEqual(sorted(self.calls), ["trim 1", "trim 1", "trim 3"])
        self.assertFalse(any(r["is_error"] for r in self.rows()))

    def test_trim_ks_ignores_stray_entries(self):
        base = C.RESULTS / "trims" / "f" / "haiku-high" / "skill"
        for name in ("10", "2", "notes"):
            (base / name).mkdir(parents=True)
            (base / name / "trimmed.md").write_text("x")
        (base / "README").write_text("x")
        self.assertEqual(P.trim_ks("f", "haiku-high", "skill"), [2, 10])
        self.assertEqual(P.trims_available("f", "haiku-high", "skill"), 2)

    def test_arm_without_trims_is_skipped(self):
        log = self.main("--files", "daveshap-default-ci", "--arms", "oneline")
        self.assertIn("skip daveshap-default-ci/haiku-high/oneline: no trims yet", log)
        self.assertEqual(self.calls, [])

    def test_rerun_errors(self):
        args = ("--files", "daveshap-default-ci", "--tasks", "terse-regex", "--arms", "original", "--trials", "1")
        self.main(*args, reply=lambda n: record("", is_error=True, error="flaky"))
        self.assertTrue(self.rows()[0]["is_error"])
        self.assertIn("0 runs to do", self.main(*args))
        self.main(*args, "--rerun-errors")
        self.assertFalse(self.rows()[-1]["is_error"])

    def test_spend_cap_stops_launching_new_runs(self):
        log = self.main("--files", "daveshap-default-ci", "--arms", "original", "--trials", "1", "--concurrency", "1",
                        "--max-total-usd", "1.2")
        self.assertEqual(len(self.calls), 3)  # 0.5 + 0.5 + 0.5 crosses 1.2 on the third
        self.assertIn("stopped at spend cap $1.2", log)

    def test_usage_limit_stops_the_batch_and_is_not_recorded(self):
        def reply(n):
            return record("", is_error=True, limit_hit=True) if n == 2 else record("x", cost=0.1)
        log = self.main("--files", "daveshap-default-ci", "--arms", "original", "--trials", "1",
                        "--concurrency", "1", reply=reply)
        self.assertIn("usage limit reached", log)
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(len(self.rows()), 1)

    def test_a_limit_flag_from_an_earlier_batch_does_not_stop_a_new_one(self):
        C.LIMIT_FLAG.write_text("2026-11-26T10:00:00Z")
        log = self.main("--files", "daveshap-default-ci", "--arms", "original", "--trials", "1", "--concurrency", "1")
        self.assertNotIn("usage limit reached", log)
        self.assertEqual(len(self.rows()), 5)


if __name__ == "__main__":
    unittest.main()
