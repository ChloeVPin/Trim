"""Shared set-up for the test suite. Import it before any harness module.

  python3 -m unittest discover -s tests

Importing this module:

- puts `evals/harness` on `sys.path`, so tests import the harness the way its
  scripts import each other (`import common as C`);
- points `TRIM_SBX_ROOT` at a throwaway directory, so no sandbox lands in
  `~/trim-sbx`;
- puts a stub `claude` first on `PATH`. A test that forgets to mock the model
  gets exit code 97 and an empty record instead of starting a billed session on
  a machine where the real CLI is signed in.

Nothing here writes under `evals/results/`. Tests that exercise code which
writes results patch the output paths to a temporary directory first.
"""
from __future__ import annotations

import atexit
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HARNESS = ROOT / "evals" / "harness"

_TMP = Path(tempfile.mkdtemp(prefix="trim-tests-"))
atexit.register(shutil.rmtree, _TMP, True)

os.environ["TRIM_SBX_ROOT"] = str(_TMP / "sbx")

_BIN = _TMP / "bin"
_BIN.mkdir()
STUB_EXIT = 97
_stub = _BIN / "claude"
_stub.write_text("#!/bin/sh\necho 'the trim test suite must not call the real claude CLI' >&2\n"
                 f"exit {STUB_EXIT}\n")
_stub.chmod(0o755)
os.environ["PATH"] = f"{_BIN}{os.pathsep}{os.environ.get('PATH', '')}"

if str(HARNESS) not in sys.path:
    sys.path.insert(0, str(HARNESS))

import common as C  # noqa: E402  (after the environment above is in place)

assert C.SBX_ROOT == _TMP / "sbx", "support must be imported before any harness module"


# --------------------------------------------------------------------------
# Fake `claude -p --output-format stream-json` output
# --------------------------------------------------------------------------

def tool_use(name: str, **inp) -> dict:
    return {"type": "tool_use", "name": name, "input": inp}


def text_block(text: str) -> dict:
    return {"type": "text", "text": text}


def assistant(*blocks: dict) -> dict:
    return {"type": "assistant", "message": {"content": list(blocks)}}


def result_event(text: str = "done", *, cost: float | None = 0.01, is_error: bool = False,
                 usage: dict | None = None, num_turns: int = 1, duration_ms: int = 1000,
                 subtype: str = "success") -> dict:
    return {"type": "result", "subtype": subtype, "is_error": is_error, "result": text,
            "total_cost_usd": cost, "num_turns": num_turns, "duration_ms": duration_ms,
            "usage": usage if usage is not None else {"input_tokens": 10, "output_tokens": 5,
                                                      "cache_read_input_tokens": 2,
                                                      "cache_creation_input_tokens": 1}}


def stream(*events: dict) -> str:
    return "\n".join(json.dumps(e) for e in events) + "\n"


def completed(stdout: str = "", stderr: str = "", returncode: int = 0) -> subprocess.CompletedProcess:
    return subprocess.CompletedProcess(args=["claude"], returncode=returncode, stdout=stdout, stderr=stderr)


def record(text: str = "", *, tool_calls: list | None = None, cost: float = 0.01, is_error: bool = False,
           **extra) -> dict:
    """What `common.run_claude` returns for one run."""
    rec = {"is_error": is_error, "subtype": "success", "text": text, "all_text": text,
           "tool_calls": tool_calls or [], "cost_usd": cost,
           "usage": {"input_tokens": 10, "output_tokens": 5, "cache_read_input_tokens": 0,
                     "cache_creation_input_tokens": 0},
           "num_turns": 1, "duration_ms": 1000, "attempts": 1, "wall_s": 1.0, "exit_code": 0}
    rec.update(extra)
    return rec


def call(name: str, path: str | None = None, command: str | None = None, skill: str | None = None) -> dict:
    """One entry of a run record's `tool_calls`."""
    return {"name": name, "path": path, "command": command, "skill": skill}


# --------------------------------------------------------------------------
# Test case base
# --------------------------------------------------------------------------

class TempDirTestCase(unittest.TestCase):
    """Gives each test `self.tmp`, a fresh directory removed afterwards."""

    def setUp(self) -> None:
        super().setUp()
        self.tmp = Path(tempfile.mkdtemp(prefix="t-", dir=_TMP))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def redirect_results(self) -> Path:
        """Point the harness's results directory and usage-limit flag at a temp dir."""
        from unittest import mock
        res = self.tmp / "results"
        res.mkdir(exist_ok=True)
        for name, value in (("RESULTS", res), ("LIMIT_FLAG", res / ".limit_hit")):
            p = mock.patch.object(C, name, value)
            p.start()
            self.addCleanup(p.stop)
        return res


def ctx(text: str = "", changed: dict | None = None, tool_calls: list | None = None, **extra) -> dict:
    """A check context, as probe.py builds it."""
    c = {"text": text, "changed": changed or {}, "tool_calls": tool_calls or []}
    c.update(extra)
    return c


def git_available() -> bool:
    return shutil.which("git") is not None
