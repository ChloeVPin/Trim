"""tokens.py: size of each text on the model's own tokenizer, net of a baseline."""
from __future__ import annotations

import io
import sys
import unittest
from contextlib import redirect_stdout
from unittest import mock

from support import C, TempDirTestCase, record

import tokens as TK

FILE = "karpathy-claude-md"


def usage(n):
    return {"input_tokens": n - 7, "cache_read_input_tokens": 4, "cache_creation_input_tokens": 3, "output_tokens": 99}


class Count(TempDirTestCase):
    def test_sums_every_input_count_and_ignores_output(self):
        seen = {}

        def run(prompt, config, cwd, **kw):
            seen.update(kw, prompt=prompt, system=kw["system_prompt_file"].read_text())
            return record("OK", usage=usage(500))
        with mock.patch.object(C, "run_claude", side_effect=run):
            self.assertEqual(TK.count("some text", "haiku-high"), 500)
        self.assertEqual(seen["system"], "some text")
        self.assertEqual(seen["tools"], "")
        self.assertEqual(seen["prompt"], "Reply with OK.")

    def test_a_failed_run_is_an_error_not_a_size_of_zero(self):
        with mock.patch.object(C, "run_claude", return_value=record("", is_error=True, limit_hit=True, usage={})):
            with self.assertRaisesRegex(RuntimeError, "measurement failed"):
                TK.count("x", "haiku-high")

    def test_missing_usage_counts_as_zero(self):
        with mock.patch.object(C, "run_claude", return_value=record("", usage={})):
            self.assertEqual(TK.count("x", "haiku-high"), 0)


class Main(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.redirect_results()
        self.out = self.tmp / "tokens.jsonl"
        p = mock.patch.object(TK, "OUT", self.out)
        p.start()
        self.addCleanup(p.stop)
        self.sizes = []

    def main(self, *argv):
        def run(prompt, config, cwd, **kw):
            text = kw["system_prompt_file"].read_text()
            self.sizes.append(text)
            return record("OK", usage=usage(100 if text == "x" else 100 + len(text.split()) * 2))
        with mock.patch.object(C, "run_claude", side_effect=run), \
                mock.patch.object(sys, "argv", ["tokens.py", "--files", FILE, "--configs", "haiku-high",
                                                "--concurrency", "1", *argv]), redirect_stdout(io.StringIO()):
            TK.main()

    def test_baseline_is_measured_once_and_subtracted(self):
        d = C.trim_dir(FILE, "haiku-high", "skill", 1)
        d.mkdir(parents=True)
        (d / "trimmed.md").write_text("five words in this trim")
        self.main("--arms", "original,skill")
        rows = {r["arm"]: r for r in C.read_jsonl(self.out)}
        self.assertEqual(rows["-"]["file"], "_baseline")
        self.assertEqual(rows["-"]["tokens"], 100)
        self.assertEqual(rows["skill"]["tokens"], 10)
        self.assertEqual(rows["skill"]["words"], 5)
        self.assertEqual(rows["original"]["tokens"], 2 * C.words(C.original_text(FILE)))
        self.assertEqual(rows["original"]["chars"], len(C.original_text(FILE)))
        n = len(self.sizes)
        self.main("--arms", "original,skill")
        self.assertEqual(len(self.sizes), n)  # nothing measured twice, baseline included

    def test_failed_measurements_are_not_recorded(self):
        def run(prompt, config, cwd, **kw):
            text = kw["system_prompt_file"].read_text()
            if text == "x":
                return record("OK", usage=usage(100))
            return record("", is_error=True, error="usage limit reached", usage={})
        buf = io.StringIO()
        with mock.patch.object(C, "run_claude", side_effect=run), \
                mock.patch.object(sys, "argv", ["tokens.py", "--files", FILE, "--configs", "haiku-high",
                                                "--arms", "original"]), redirect_stdout(buf):
            TK.main()
        self.assertEqual([r["arm"] for r in C.read_jsonl(self.out)], ["-"])  # only the baseline
        self.assertIn("1 measurements failed", buf.getvalue())

    def test_a_failed_baseline_stops_before_anything_is_recorded(self):
        with mock.patch.object(C, "run_claude", return_value=record("", is_error=True, usage={})), \
                mock.patch.object(sys, "argv", ["tokens.py", "--files", FILE, "--configs", "haiku-high",
                                                "--arms", "original"]), redirect_stdout(io.StringIO()):
            with self.assertRaises(RuntimeError):
                TK.main()
        self.assertEqual(C.read_jsonl(self.out), [])

    def test_net_size_is_never_negative(self):
        def run(prompt, config, cwd, **kw):
            return record("OK", usage=usage(100 if kw["system_prompt_file"].read_text() == "x" else 90))
        with mock.patch.object(C, "run_claude", side_effect=run), \
                mock.patch.object(sys, "argv", ["tokens.py", "--files", FILE, "--configs", "haiku-high",
                                                "--arms", "original"]), redirect_stdout(io.StringIO()):
            TK.main()
        self.assertEqual([r["tokens"] for r in C.read_jsonl(self.out) if r["arm"] == "original"], [0])


if __name__ == "__main__":
    unittest.main()
