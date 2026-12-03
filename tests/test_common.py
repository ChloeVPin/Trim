"""common.py: files, corpus access, sandboxes, git helpers, the stream parser and run_claude.

No test here starts a model. run_claude is exercised against a patched
subprocess.run that replays stream-json, plus one end-to-end call to the stub
`claude` that support.py puts on PATH.
"""
from __future__ import annotations

import gzip
import json
import subprocess
import unittest
from pathlib import Path
from unittest import mock

import support
from support import C, TempDirTestCase, assistant, completed, result_event, stream, text_block, tool_use


class Text(unittest.TestCase):
    def test_words(self):
        self.assertEqual(C.words(""), 0)
        self.assertEqual(C.words("  one\ttwo\nthree  "), 3)

    def test_sha256_is_utf8_hex(self):
        self.assertEqual(C.sha256("abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        self.assertEqual(len(C.sha256("é")), 64)


class Jsonl(TempDirTestCase):
    def test_round_trip_and_unicode(self):
        p = self.tmp / "sub" / "x.jsonl"
        C.append_jsonl(p, {"a": 1, "s": "café"})
        C.append_jsonl(p, {"a": 2})
        self.assertIn("café", p.read_text())  # ensure_ascii=False
        self.assertEqual(C.read_jsonl(p), [{"a": 1, "s": "café"}, {"a": 2}])

    def test_missing_file_reads_as_empty(self):
        self.assertEqual(C.read_jsonl(self.tmp / "none.jsonl"), [])

    def test_blank_and_corrupt_lines_are_skipped(self):
        p = self.tmp / "x.jsonl"
        p.write_text('{"a": 1}\n\n   \n{not json\n{"a": 2}\n{"a": 3')  # last line cut off mid-write
        self.assertEqual(C.read_jsonl(p), [{"a": 1}, {"a": 2}])

    def test_reads_gzipped_copy_when_plain_file_is_absent(self):
        p = self.tmp / "runs.jsonl"
        Path(str(p) + ".gz").write_bytes(gzip.compress(b'{"a": 1}\n{"a": 2}\n'))
        self.assertEqual(C.read_jsonl(p), [{"a": 1}, {"a": 2}])

    def test_plain_file_wins_over_gzipped_copy(self):
        # evals/README.md: gunzip before adding runs; after that the plain file is the truth.
        p = self.tmp / "runs.jsonl"
        p.write_text('{"a": "plain"}\n')
        Path(str(p) + ".gz").write_bytes(gzip.compress(b'{"a": "gz"}\n'))
        self.assertEqual(C.read_jsonl(p), [{"a": "plain"}])

    def test_appending_beside_a_gzipped_copy_is_refused(self):
        # the new plain file would hide every gzipped record from read_jsonl
        p = self.tmp / "runs.jsonl"
        Path(str(p) + ".gz").write_bytes(gzip.compress(b'{"a": 1}\n'))
        with self.assertRaisesRegex(RuntimeError, "gunzip -k"):
            C.append_jsonl(p, {"a": 2})
        self.assertFalse(p.exists())
        p.write_text('{"a": 1}\n')  # after gunzip -k, appending is fine
        C.append_jsonl(p, {"a": 2})
        self.assertEqual(C.read_jsonl(p), [{"a": 1}, {"a": 2}])

    def test_concurrent_appends_do_not_interleave(self):
        from concurrent.futures import ThreadPoolExecutor
        p = self.tmp / "x.jsonl"
        with ThreadPoolExecutor(8) as pool:
            list(pool.map(lambda i: C.append_jsonl(p, {"i": i, "pad": "x" * 2000}), range(200)))
        rows = C.read_jsonl(p)
        self.assertEqual(sorted(r["i"] for r in rows), list(range(200)))


class Corpus(unittest.TestCase):
    def test_splits(self):
        dev, held, every = C.corpus_ids("dev"), C.corpus_ids("heldout"), C.corpus_ids("all")
        self.assertEqual(sorted(dev + held), every)
        self.assertEqual(C.corpus_ids(None), every)
        self.assertEqual(len(dev), 4)
        self.assertEqual(len(held), 7)
        self.assertEqual(every, sorted(every))

    def test_unknown_split_is_empty(self):
        self.assertEqual(C.corpus_ids("nonsense"), [])

    def test_source_meta_and_original_text(self):
        meta = C.source_meta("karpathy-claude-md")
        self.assertEqual(meta["id"], "karpathy-claude-md")
        self.assertEqual(C.words(C.original_text("karpathy-claude-md")), meta["words"])

    def test_load_probe(self):
        self.assertEqual(C.load_probe("taubench-airline")["id"], "taubench-airline")
        with self.assertRaises(FileNotFoundError):
            C.load_probe("no-such-file")


class Variants(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.redirect_results()

    def test_trim_dir_layout(self):
        self.assertEqual(C.trim_dir("f", "haiku-high", "skill", 2),
                         C.RESULTS / "trims" / "f" / "haiku-high" / "skill" / "2")

    def test_none_arm_has_no_text(self):
        self.assertIsNone(C.variant_text("karpathy-claude-md", "haiku-high", "none", 1))

    def test_original_arm_is_the_corpus_file(self):
        self.assertEqual(C.variant_text("karpathy-claude-md", "haiku-high", "original", 3),
                         C.original_text("karpathy-claude-md"))

    def test_trimmed_arm_reads_its_trim(self):
        d = C.trim_dir("karpathy-claude-md", "haiku-high", "skill", 2)
        d.mkdir(parents=True)
        (d / "trimmed.md").write_text("short")
        self.assertEqual(C.variant_text("karpathy-claude-md", "haiku-high", "skill", 2), "short")

    def test_missing_trim_is_an_error_not_an_empty_text(self):
        with self.assertRaisesRegex(FileNotFoundError, "missing trim"):
            C.variant_text("karpathy-claude-md", "haiku-high", "skill", 9)


class Sandbox(TempDirTestCase):
    def test_sandboxes_live_under_the_test_root(self):
        sbx = C.make_sandbox()
        self.addCleanup(__import__("shutil").rmtree, sbx, True)
        self.assertTrue(sbx.is_dir())
        self.assertEqual(sbx.parent, C.SBX_ROOT)
        self.assertNotEqual(sbx, C.make_sandbox())

    def test_scaffold_is_copied(self):
        sbx = C.make_sandbox("js-cart")
        self.addCleanup(__import__("shutil").rmtree, sbx, True)
        self.assertTrue((sbx / "src" / "cart.js").exists())
        self.assertEqual((sbx / "package.json").read_text(),
                         (C.SCAFFOLDS / "js-cart" / "package.json").read_text())

    def test_snapshot_and_changed_files(self):
        root = self.tmp / "s"
        (root / "src").mkdir(parents=True)
        (root / "src" / "a.js").write_text("a")
        (root / "keep.txt").write_text("k")
        (root / ".git").mkdir()
        (root / ".git" / "HEAD").write_text("ref")
        before = C.snapshot(root)
        self.assertEqual(set(before), {"src/a.js", "keep.txt"})  # .git is never part of a snapshot
        (root / "src" / "a.js").write_text("changed")
        (root / "new" ).mkdir()
        (root / "new" / "b.md").write_text("b")
        (root / ".git" / "HEAD").write_text("other")
        self.assertEqual(C.changed_files(root, before), {"src/a.js": "changed", "new/b.md": "b"})

    def test_changed_files_caps_content(self):
        root = self.tmp / "s"
        root.mkdir()
        (root / "big.txt").write_text("x" * 250_000)
        self.assertEqual(len(C.changed_files(root, {})["big.txt"]), 200_000)

    def test_changed_files_tolerates_binary(self):
        root = self.tmp / "s"
        root.mkdir()
        (root / "b.bin").write_bytes(b"\xff\xfe\x00")
        self.assertIn("b.bin", C.changed_files(root, {}))


@unittest.skipUnless(support.git_available(), "git not installed")
class Git(TempDirTestCase):
    def test_init_gives_one_commit_on_main(self):
        root = self.tmp / "repo"
        root.mkdir()
        (root / "a.txt").write_text("a")
        C.git_init(root)
        self.assertEqual(C.git_branch(root), "main")
        self.assertEqual(C.git_commit_count(root, "main"), 1)

    def test_commit_count_of_missing_ref_is_minus_one(self):
        root = self.tmp / "repo"
        root.mkdir()
        self.assertEqual(C.git_commit_count(root, "main"), -1)


class ParseStream(unittest.TestCase):
    def test_full_stream(self):
        out = stream(
            {"type": "system", "subtype": "init"},
            assistant(text_block("Looking."), tool_use("Read", file_path="src/a.js")),
            assistant(tool_use("Glob", pattern="**/*.md"), tool_use("Bash", command="git status"),
                      tool_use("Skill", skill="trim")),
            assistant(text_block("Done.")),
            result_event("Final answer", cost=0.25, num_turns=4, duration_ms=1234,
                         usage={"input_tokens": 1, "output_tokens": 2, "cache_read_input_tokens": 3,
                                "cache_creation_input_tokens": 4, "server_tool_use": {"x": 1}}),
        )
        rec = C._parse_stream("garbage line\n" + out)
        self.assertFalse(rec["is_error"])
        self.assertEqual(rec["text"], "Final answer")
        self.assertEqual(rec["all_text"], "Looking.\nDone.")
        self.assertEqual(rec["cost_usd"], 0.25)
        self.assertEqual(rec["num_turns"], 4)
        self.assertEqual(rec["duration_ms"], 1234)
        self.assertEqual(rec["usage"], {"input_tokens": 1, "output_tokens": 2, "cache_read_input_tokens": 3,
                                        "cache_creation_input_tokens": 4})
        self.assertEqual(rec["tool_calls"], [
            {"name": "Read", "path": "src/a.js", "command": None, "skill": None},
            {"name": "Glob", "path": "**/*.md", "command": None, "skill": None},
            {"name": "Bash", "path": None, "command": "git status", "skill": None},
            {"name": "Skill", "path": None, "command": None, "skill": "trim"},
        ])

    def test_path_key_is_used_when_file_path_is_absent(self):
        rec = C._parse_stream(stream(assistant(tool_use("Grep", path="src")), result_event()))
        self.assertEqual(rec["tool_calls"][0]["path"], "src")

    def test_tool_use_with_null_input(self):
        rec = C._parse_stream(stream(assistant({"type": "tool_use", "name": "X", "input": None}), result_event()))
        self.assertEqual(rec["tool_calls"], [{"name": "X", "path": None, "command": None, "skill": None}])

    def test_missing_result_is_an_error_that_keeps_partial_output(self):
        rec = C._parse_stream(stream(assistant(text_block("partial"), tool_use("Write", file_path="x"))))
        self.assertTrue(rec["is_error"])
        self.assertTrue(rec["result_missing"])
        self.assertEqual(rec["text"], "partial")
        self.assertEqual(len(rec["tool_calls"]), 1)
        self.assertEqual(rec["cost_usd"], 0.0)

    def test_error_result_and_null_fields(self):
        ev = result_event(None, cost=None, is_error=True, usage=None)
        ev["usage"] = None
        rec = C._parse_stream(stream(ev))
        self.assertTrue(rec["is_error"])
        self.assertEqual(rec["text"], "")
        self.assertEqual(rec["cost_usd"], 0.0)
        self.assertEqual(rec["usage"], {"input_tokens": 0, "output_tokens": 0, "cache_read_input_tokens": 0,
                                        "cache_creation_input_tokens": 0})

    def test_last_result_event_wins(self):
        rec = C._parse_stream(stream(result_event("first"), result_event("second")))
        self.assertEqual(rec["text"], "second")


class RunClaude(TempDirTestCase):
    """run_claude with subprocess.run patched: command line, retries, limits, timeouts."""

    def setUp(self):
        super().setUp()
        self.redirect_results()
        self.sleep = mock.patch.object(C.time, "sleep").start()
        self.addCleanup(mock.patch.stopall)

    def run_with(self, outputs, **kw):
        it = iter(outputs)

        def fake_run(cmd, **opts):
            self.cmds.append(cmd)
            self.opts.append(opts)
            out = next(it)
            if isinstance(out, BaseException):
                raise out
            return out
        self.cmds, self.opts = [], []
        with mock.patch.object(C.subprocess, "run", side_effect=fake_run):
            return C.run_claude("do it", kw.pop("config", "haiku-high"), self.tmp, **kw)

    def flag(self, cmd, name):
        return cmd[cmd.index(name) + 1] if name in cmd else None

    def test_command_line_defaults(self):
        rec = self.run_with([completed(stream(result_event("ok")))])
        cmd = self.cmds[0]
        self.assertEqual(cmd[:3], ["claude", "-p", "do it"])
        self.assertEqual(self.flag(cmd, "--model"), "claude-haiku-5-5")
        self.assertEqual(self.flag(cmd, "--effort"), "high")
        self.assertEqual(self.flag(cmd, "--output-format"), "stream-json")
        self.assertEqual(self.flag(cmd, "--setting-sources"), "project")
        self.assertEqual(self.flag(cmd, "--max-budget-usd"), "1.5")
        self.assertEqual(self.flag(cmd, "--tools"), "")
        for f in ("--verbose", "--no-session-persistence", "--strict-mcp-config", "--disable-slash-commands",
                  "--exclude-dynamic-system-prompt-sections"):
            self.assertIn(f, cmd)
        for f in ("--allowedTools", "--permission-mode", "--system-prompt-file"):
            self.assertNotIn(f, cmd)
        self.assertEqual(self.opts[0]["cwd"], self.tmp)
        self.assertIs(self.opts[0]["stdin"], subprocess.DEVNULL)
        self.assertEqual(self.opts[0]["timeout"], 900)
        self.assertEqual(rec["text"], "ok")
        self.assertEqual(rec["attempts"], 1)
        self.assertEqual(rec["exit_code"], 0)
        self.assertIn("wall_s", rec)

    def test_command_line_options(self):
        sp = self.tmp / "sp.txt"
        self.run_with([completed(stream(result_event()))], config="opus-medium", system_prompt_file=sp,
                      tools="Read,Write", allowed_tools="Read", permission_mode="acceptEdits", slash=True,
                      budget=0.5, timeout=60)
        cmd = self.cmds[0]
        self.assertEqual(self.flag(cmd, "--model"), "claude-opus-5-5")
        self.assertEqual(self.flag(cmd, "--effort"), "medium")
        self.assertEqual(self.flag(cmd, "--system-prompt-file"), str(sp))
        self.assertNotIn("--exclude-dynamic-system-prompt-sections", cmd)
        self.assertEqual(self.flag(cmd, "--tools"), "Read,Write")
        self.assertEqual(self.flag(cmd, "--allowedTools"), "Read")
        self.assertEqual(self.flag(cmd, "--permission-mode"), "acceptEdits")
        self.assertNotIn("--disable-slash-commands", cmd)
        self.assertEqual(self.flag(cmd, "--max-budget-usd"), "0.5")
        self.assertEqual(self.opts[0]["timeout"], 60)

    def test_unknown_config_is_a_key_error(self):
        with self.assertRaises(KeyError):
            C.run_claude("x", "gpt-whatever", self.tmp)

    def test_retryable_error_is_retried_with_backoff(self):
        bad = completed(stream(result_event("API Error: 529 overloaded", is_error=True)))
        rec = self.run_with([bad, bad, completed(stream(result_event("ok")))])
        self.assertEqual(rec["text"], "ok")
        self.assertEqual(rec["attempts"], 3)
        self.assertEqual([c.args[0] for c in self.sleep.call_args_list], [15, 30])

    def test_retries_are_bounded(self):
        bad = completed(stream(result_event("rate limit", is_error=True)))
        rec = self.run_with([bad, bad], retries=1)
        self.assertTrue(rec["is_error"])
        self.assertEqual(rec["attempts"], 2)
        self.assertEqual(len(self.cmds), 2)

    def test_non_retryable_error_is_returned_at_once(self):
        rec = self.run_with([completed(stream(result_event("Invalid model name", is_error=True)))])
        self.assertTrue(rec["is_error"])
        self.assertEqual(len(self.cmds), 1)
        self.sleep.assert_not_called()

    def test_successful_reply_mentioning_a_timeout_is_not_retried(self):
        rec = self.run_with([completed(stream(result_event("I added a timeout of 502 ms")))])
        self.assertFalse(rec["is_error"])
        self.assertEqual(len(self.cmds), 1)

    def test_missing_result_uses_stderr_as_error_and_is_retried_when_transient(self):
        crash = completed("", stderr="Error: fetch failed", returncode=1)
        rec = self.run_with([crash, completed(stream(result_event("ok")))])
        self.assertEqual(rec["text"], "ok")
        self.assertEqual(rec["attempts"], 2)

    def test_missing_result_records_exit_code_and_error(self):
        rec = self.run_with([completed("", stderr="boom", returncode=2)], retries=0)
        self.assertTrue(rec["is_error"])
        self.assertEqual(rec["exit_code"], 2)
        self.assertEqual(rec["error"], "boom")

    def test_timeout_becomes_an_error_record_and_is_retried(self):
        rec = self.run_with([subprocess.TimeoutExpired("claude", 5), completed(stream(result_event("ok")))],
                            timeout=5)
        self.assertEqual(rec["text"], "ok")
        self.assertEqual(rec["attempts"], 2)

    def test_timeout_record_shape(self):
        rec = self.run_with([subprocess.TimeoutExpired("claude", 5)], timeout=5, retries=0)
        self.assertTrue(rec["is_error"])
        self.assertEqual(rec["error"], "timeout after 5s")
        self.assertEqual(rec["cost_usd"], 0.0)
        self.assertEqual(rec["tool_calls"], [])

    def test_usage_limit_stops_and_raises_the_flag(self):
        lim = completed(stream(result_event("You've hit your weekly usage limit", is_error=True)))
        self.assertFalse(C.limit_hit())
        rec = self.run_with([lim, completed(stream(result_event("never reached")))])
        self.assertTrue(rec["is_error"])
        self.assertTrue(rec["limit_hit"])
        self.assertEqual(len(self.cmds), 1)
        self.assertTrue(C.limit_hit())
        self.assertRegex(C.LIMIT_FLAG.read_text(), r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")

    def test_usage_limit_in_stderr(self):
        rec = self.run_with([completed("", stderr="Claude usage limit reached. Resets at 5pm", returncode=1)])
        self.assertTrue(rec["limit_hit"])

    def test_clear_limit(self):
        C.LIMIT_FLAG.write_text("2026-01-01T00:00:00Z")
        C.clear_limit()
        self.assertFalse(C.limit_hit())
        C.clear_limit()  # clearing twice is fine


class Providers(TempDirTestCase):
    """evals/README.md: a non-Claude config goes through PROVIDERS, never through the claude CLI."""

    def test_unimplemented_provider_fails_loudly_instead_of_running_claude(self):
        with mock.patch.dict(C.CONFIGS, {"astra-medium": {"provider": "openai", "model": "gpt-6.2-astra",
                                                          "effort": "medium"}}), \
                mock.patch.object(C.subprocess, "run", side_effect=AssertionError("claude CLI started")):
            with self.assertRaisesRegex(RuntimeError, "No runner configured for provider 'openai'"):
                C.run_claude("hi", "astra-medium", self.tmp)

    def test_registered_adapter_receives_every_argument(self):
        seen = {}

        def adapter(prompt, config, cwd, **kw):
            seen.update(prompt=prompt, config=config, cwd=cwd, **kw)
            return support.record("from adapter")
        with mock.patch.dict(C.CONFIGS, {"astra-medium": {"provider": "openai", "model": "gpt-6.2-astra",
                                                          "effort": "medium"}}), \
                mock.patch.dict(C.PROVIDERS, {"openai": adapter}):
            rec = C.run_claude("hi", "astra-medium", self.tmp, tools="Read", allowed_tools="Read",
                               permission_mode="acceptEdits", slash=True, budget=0.3, timeout=10, retries=0)
        self.assertEqual(rec["text"], "from adapter")
        self.assertEqual(seen, {"prompt": "hi", "config": "astra-medium", "cwd": self.tmp,
                                "system_prompt_file": None, "tools": "Read", "allowed_tools": "Read",
                                "permission_mode": "acceptEdits", "slash": True, "budget": 0.3,
                                "timeout": 10, "retries": 0})

    def test_unknown_provider_name(self):
        with mock.patch.dict(C.CONFIGS, {"x": {"provider": "acme", "model": "m", "effort": "low"}}):
            with self.assertRaisesRegex(RuntimeError, "'acme'"):
                C.run_claude("hi", "x", self.tmp)

    def test_every_shipped_config_is_claude(self):
        self.assertEqual({c["provider"] for c in C.CONFIGS.values()}, {"claude"})

    def test_placeholders_raise_with_pointer_to_docs(self):
        with self.assertRaisesRegex(RuntimeError, "Running on other providers"):
            C.PROVIDERS["google"]("x", "c", Path("."))


class StubSafetyNet(TempDirTestCase):
    """The stub on PATH is what a forgotten mock would hit. Prove it is there and harmless."""

    def test_stub_shadows_any_real_cli(self):
        r = subprocess.run(["claude", "--version"], capture_output=True, text=True)
        self.assertEqual(r.returncode, support.STUB_EXIT)
        self.assertIn("must not call the real claude CLI", r.stderr)

    def test_unmocked_run_claude_comes_back_as_an_error_record(self):
        self.redirect_results()
        rec = C.run_claude("hello", "haiku-high", self.tmp, retries=0)
        self.assertTrue(rec["is_error"])
        self.assertTrue(rec["result_missing"])
        self.assertEqual(rec["exit_code"], support.STUB_EXIT)
        self.assertFalse(C.limit_hit())


if __name__ == "__main__":
    unittest.main()
