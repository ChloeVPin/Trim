"""Glob matching for agent-mode checks (common._match_glob).

Probe files select changed files with globs such as `claudedocs/**/*.md`. The
harness matches them with `PurePosixPath.full_match`, which exists only from
Python 3.13; evals/README.md promises 3.10+. On older versions the harness uses
its own translation, and these tests hold it to the native semantics: the
differential test compares the two on every glob the probes use.
"""
from __future__ import annotations

import itertools
import json
import sys
import unittest
from pathlib import PurePosixPath

from support import C, ROOT

NATIVE = hasattr(PurePosixPath, "full_match")


def probe_globs() -> list[str]:
    out = set()
    for f in sorted((ROOT / "evals" / "probes").glob("*.json")):
        for t in json.loads(f.read_text())["tasks"]:
            for chk in t["checks"]:
                for p in (chk.get("all") or []) + (chk.get("any") or []):
                    if "glob" in p:
                        out.update(g.strip() for g in p["glob"].split("|"))
    return sorted(out)


EXTRA_PATTERNS = [
    "**", "*", "*.md", "a/*", "a/**", "a/**/b", "a/**/**/b", "**/**/c", "a/**/**", "a**b", "a*b*c",
    "?.md", "a?c", "a//b", "./a/b", "a/b/", "tests/**", "components/*/**", "src/**|**/*.ts",
    "a+b", "a(b)", "a.b", "a{b}", "a$b", "a^b", "*.test.*", "**/*.test.*", "x/**/y/**/z",
]
PATHS = [
    "", "a", "b", "c", "a.md", "A.md", "a.MD", ".hidden", "ab", "abc", "axbyc", "a/b", "a/c", "a/x/b",
    "a/x/y/b", "a/b/c", "a/b/c/d", "tests", "tests/a.js", "tests/a/b.js", "components/a.tsx",
    "components/x/a.tsx", "components/x/y/a.tsx", "src/cart.test.js", "src/a/cart.spec.ts", "cart.test.js",
    "lib/clamp.ts", "claudedocs/r.md", "claudedocs/a/r.md", "docs/ja/index.md", "a+b", "a(b)", "a.b",
    "axb", "a{b}", "a$b", "a^b", "x/y/z", "x/1/y/2/z", "plans/p.md", "a/b/", "dir/.env",
]


class KnownCases(unittest.TestCase):
    """Behaviour the probes depend on, checked on whatever Python runs the suite."""

    cases = [
        ("claudedocs/r.md", "claudedocs/**/*.md", True),
        ("claudedocs/a/b/r.md", "claudedocs/**/*.md", True),
        ("docs/r.md", "claudedocs/**/*.md", False),
        ("claudedocs/r.txt", "claudedocs/**/*.md", False),
        ("cart.test.js", "*.test.*", True),
        ("src/cart.test.js", "*.test.*", False),        # `*` never crosses a slash
        ("src/cart.test.js", "src/**/*.test.*", True),   # `**` may span zero directories
        ("src/a/b/cart.spec.ts", "src/**/*.spec.*", True),
        ("tests/a.js", "tests/**", True),
        ("tests/a/b.js", "tests/**", True),
        ("tests", "tests/**", False),                    # the directory itself is not inside it
        ("components/a.tsx", "components/*/**", False),
        ("components/x/a.tsx", "components/*/**", True),
        ("x/y", "*", False),
        (".env", "*", True),                             # dotfiles are not hidden from `*`
        ("anything/at/all.py", "**", True),
        ("A.md", "*.md", True),
        ("a.MD", "*.md", False),                         # case-sensitive, as on POSIX
        ("lib/clamp.ts", "lib/clamp.ts", True),
        ("lib/clamp.tsx", "lib/clamp.ts", False),
        ("a+b", "a+b", True),                            # regex metacharacters are literal
        ("aab", "a+b", False),
    ]

    def test_cases(self):
        for path, glob, want in self.cases:
            with self.subTest(path=path, glob=glob):
                self.assertIs(C._match_glob(path, glob), want)

    def test_alternatives(self):
        self.assertTrue(C._match_glob("__tests__/a.js", "tests/**|__tests__/**|test/**"))
        self.assertTrue(C._match_glob("__tests__/a.js", " tests/** | __tests__/** "))
        self.assertFalse(C._match_glob("spec/a.js", "tests/**|__tests__/**|test/**"))


class Fallback(unittest.TestCase):
    """The translation used where full_match does not exist, tested on every Python."""

    def test_matches_native_on_probe_globs_and_edge_cases(self):
        if not NATIVE:
            self.skipTest("native full_match needs Python 3.13+; KnownCases covers this version")
        patterns = sorted(set(probe_globs()) | {g for p in EXTRA_PATTERNS for g in p.split("|")})
        mismatches = [(path, pat, PurePosixPath(path).full_match(pat))
                      for path, pat in itertools.product(PATHS, patterns)
                      if C._fallback_full_match(path, pat) != PurePosixPath(path).full_match(pat)]
        self.assertEqual(mismatches, [], "fallback disagrees with PurePosixPath.full_match")

    def test_known_cases_without_native(self):
        for path, glob, want in KnownCases.cases:
            with self.subTest(path=path, glob=glob):
                self.assertIs(C._fallback_full_match(path, glob), want)

    def test_character_classes_are_refused_not_guessed(self):
        with self.assertRaisesRegex(ValueError, "3.13"):
            C._fallback_full_match("a.md", "[ab].md")

    def test_empty_pattern_matches_only_the_empty_path_like_native(self):
        self.assertFalse(C._fallback_full_match("a", ""))
        self.assertTrue(C._fallback_full_match("", ""))

    def test_match_glob_uses_native_when_present(self):
        from unittest import mock
        if NATIVE:
            with mock.patch.object(C, "_fallback_full_match", side_effect=AssertionError("fallback used")):
                self.assertTrue(C._match_glob("a/b.md", "a/*.md"))
        else:
            self.assertTrue(C._match_glob("a/b.md", "a/*.md"))


class ProbeGlobsArePortable(unittest.TestCase):
    def test_no_probe_glob_needs_python_313(self):
        # Character classes are the one feature the fallback refuses.
        self.assertEqual([g for g in probe_globs() if "[" in g], [])


if __name__ == "__main__":
    unittest.main(verbosity=2 if "-v" in sys.argv else 1)
