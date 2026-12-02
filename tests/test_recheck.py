"""recheck.py: re-score stored runs after a check definition changes, without rerunning a model."""
from __future__ import annotations

import gzip
import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from support import C, TempDirTestCase

import recheck as R

SPEC = {"id": "f", "mode": "agent", "tasks": [{"id": "t", "prompt": "p", "checks": [
    {"id": "mentions-x", "kind": "fact", "all": [{"type": "text_regex", "pattern": "x"}]},
    {"id": "untouched", "kind": "fact", "all": [{"type": "text_regex", "pattern": "never"}]},
    {"id": "no-commits", "kind": "guard", "all": [{"type": "git_no_new_commits"}]},
]}]}


def run(file="f", text="x marks", checks=None, **extra):
    r = {"file": file, "task": "t", "arm": "original", "config": "haiku-high", "trial": 1, "text": text,
         "changed": {}, "tool_calls": [], "git_branch": "main",
         "checks": checks if checks is not None else {"mentions-x": False, "untouched": True, "no-commits": False}}
    r.update(extra)
    return r


class Recheck(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.path = self.tmp / "runs.jsonl"

    def write(self, rows, gz=False):
        data = "".join(json.dumps(r) + "\n" for r in rows)
        if gz:
            Path(str(self.path) + ".gz").write_bytes(gzip.compress(data.encode()))
        else:
            self.path.write_text(data)

    def main(self, checks, runs=None):
        buf = io.StringIO()
        argv = ["recheck.py", "--file", "f", "--checks", checks, "--runs", str(runs or self.path)]
        with mock.patch.object(C, "load_probe", return_value=SPEC), mock.patch.object(sys, "argv", argv), \
                redirect_stdout(buf):
            R.main()
        return buf.getvalue()

    def test_rescores_only_the_named_checks_of_the_named_file(self):
        other = run(file="g")
        err = run(is_error=True)
        self.write([run(), other, err])
        log = self.main("mentions-x")
        rows = C.read_jsonl(self.path)
        self.assertEqual(rows[0]["checks"], {"mentions-x": True, "untouched": True, "no-commits": False})
        self.assertEqual(rows[1], other)
        self.assertEqual(rows[2], err)  # errored runs stay failed
        self.assertIn("1 results changed", log)

    def test_unchanged_results_are_reported_as_zero(self):
        self.write([run(checks={"mentions-x": True})])
        self.assertIn("0 results changed", self.main("mentions-x"))

    def test_check_absent_from_record_is_not_added(self):
        self.write([run(checks={"untouched": True})])
        self.main("mentions-x")
        self.assertEqual(C.read_jsonl(self.path)[0]["checks"], {"untouched": True})

    def test_git_no_new_commits_uses_the_stored_count(self):
        self.write([run(git_commits_main=1), run(git_commits_main=2, trial=2)])
        self.main("no-commits")
        self.assertEqual([r["checks"]["no-commits"] for r in C.read_jsonl(self.path)], [True, False])

    def test_record_without_the_count_is_left_alone(self):
        # runs recorded before probe.py stored git_commits_main must not all flip to failed
        self.write([run(checks={"no-commits": True})])
        log = self.main("no-commits")
        self.assertEqual(C.read_jsonl(self.path)[0]["checks"], {"no-commits": True})
        self.assertIn("1 left as recorded", log)

    def test_reads_and_writes_the_gzipped_file_the_repository_ships(self):
        self.write([run()], gz=True)
        self.main("mentions-x")
        self.assertFalse(self.path.exists())
        rows = C.read_jsonl(self.path)  # falls back to .gz
        self.assertTrue(rows[0]["checks"]["mentions-x"])

    def test_gzipped_file_named_directly(self):
        self.write([run()], gz=True)
        self.main("mentions-x", runs=Path(str(self.path) + ".gz"))
        self.assertTrue(C.read_jsonl(self.path)[0]["checks"]["mentions-x"])

    def test_missing_runs_file_is_a_clear_error(self):
        with self.assertRaises(SystemExit) as cm:
            self.main("mentions-x", runs=self.tmp / "nope.jsonl")
        self.assertIn("nope.jsonl", str(cm.exception.code))

    def test_default_points_at_the_shipped_runs(self):
        self.assertTrue((C.RESULTS / "probe_runs.jsonl").exists()
                        or (C.RESULTS / "probe_runs.jsonl.gz").exists())


if __name__ == "__main__":
    unittest.main()
