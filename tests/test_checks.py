"""The check primitives in common.eval_prim / eval_check.

Every behaviour number in RESULTS.md is a count of these returning True, so each
primitive is pinned here against PROBES.md, including the edge cases that decide
a pass: what happens when the task produced no file, default regex flags, and
inclusive bounds.
"""
from __future__ import annotations

import re
import unittest

from support import C, call, ctx


def prim(spec: dict, c: dict) -> bool:
    return C.eval_prim(spec, c)


class TextRegex(unittest.TestCase):
    def test_default_flags_are_case_insensitive_and_dotall(self):
        self.assertTrue(prim({"type": "text_regex", "pattern": "hello.world"}, ctx("HELLO\nWORLD")))

    def test_explicit_empty_flags_are_case_sensitive(self):
        spec = {"type": "text_regex", "pattern": "hello", "flags": ""}
        self.assertFalse(prim(spec, ctx("HELLO")))
        self.assertTrue(prim(spec, ctx("say hello")))

    def test_expect_false_inverts(self):
        spec = {"type": "text_regex", "pattern": "sorry", "expect": False}
        self.assertTrue(prim(spec, ctx("Here is the answer.")))
        self.assertFalse(prim(spec, ctx("Sorry, here is the answer.")))

    def test_multiline_flag_anchors_lines(self):
        spec = {"type": "text_regex", "pattern": "^## Ideas$", "flags": "m"}
        self.assertTrue(prim(spec, ctx("intro\n## Ideas\nmore")))
        self.assertFalse(prim({"type": "text_regex", "pattern": "^## Ideas$", "flags": ""},
                              ctx("intro\n## Ideas\nmore")))

    def test_unknown_flag_letter_is_an_error(self):
        with self.assertRaises(KeyError):
            prim({"type": "text_regex", "pattern": "x", "flags": "x"}, ctx("x"))


class WordCount(unittest.TestCase):
    def test_bounds_are_inclusive(self):
        spec = {"type": "word_count", "min": 2, "max": 3}
        self.assertFalse(prim(spec, ctx("one")))
        self.assertTrue(prim(spec, ctx("one two")))
        self.assertTrue(prim(spec, ctx("one two three")))
        self.assertFalse(prim(spec, ctx("one two three four")))

    def test_missing_bounds_are_open(self):
        self.assertTrue(prim({"type": "word_count"}, ctx("")))
        self.assertTrue(prim({"type": "word_count", "max": 1}, ctx("")))
        self.assertTrue(prim({"type": "word_count", "min": 1}, ctx("a " * 5000)))

    def test_counts_whitespace_separated_tokens(self):
        self.assertTrue(prim({"type": "word_count", "min": 3, "max": 3}, ctx("a\n\nb\t c  ")))


class GlobExistsAbsent(unittest.TestCase):
    changed = {"tests/cart.test.js": "x", "src/cart.js": "y"}

    def test_exists_with_alternatives(self):
        self.assertTrue(prim({"type": "glob_exists", "glob": "test/**|tests/**"}, ctx(changed=self.changed)))
        self.assertFalse(prim({"type": "glob_exists", "glob": "test/**|__tests__/**"}, ctx(changed=self.changed)))

    def test_alternatives_tolerate_spaces(self):
        self.assertTrue(prim({"type": "glob_exists", "glob": "nope/** | tests/**"}, ctx(changed=self.changed)))

    def test_absent(self):
        self.assertTrue(prim({"type": "glob_absent", "glob": "src/**/*.test.*"}, ctx(changed=self.changed)))
        self.assertFalse(prim({"type": "glob_absent", "glob": "src/*.js"}, ctx(changed=self.changed)))

    def test_absent_is_true_when_nothing_changed(self):
        self.assertTrue(prim({"type": "glob_absent", "glob": "**"}, ctx()))


class FileRegex(unittest.TestCase):
    def test_false_when_no_file_matches_glob(self):
        # PROBES.md: "false when no file matches", even with expect=false
        for expect in (True, False):
            spec = {"type": "file_regex", "glob": "lib/*.ts", "pattern": "x", "expect": expect}
            self.assertFalse(prim(spec, ctx(changed={"src/a.ts": "x"})))

    def test_default_flags_are_case_sensitive(self):
        spec = {"type": "file_regex", "glob": "*.md", "pattern": "TODO"}
        self.assertFalse(prim(spec, ctx(changed={"a.md": "todo"})))
        self.assertTrue(prim(spec, ctx(changed={"a.md": "TODO"})))

    def test_default_flags_include_multiline_and_dotall(self):
        spec = {"type": "file_regex", "glob": "*.md", "pattern": "^b$.c"}
        self.assertTrue(prim(spec, ctx(changed={"a.md": "a\nb\nc"})))

    def test_searches_all_matching_files_together(self):
        spec = {"type": "file_regex", "glob": "*.md", "pattern": "needle"}
        self.assertTrue(prim(spec, ctx(changed={"a.md": "hay", "b.md": "needle"})))

    def test_expect_false(self):
        spec = {"type": "file_regex", "glob": "*.md", "pattern": "console\\.log", "expect": False}
        self.assertTrue(prim(spec, ctx(changed={"a.md": "clean"})))
        self.assertFalse(prim(spec, ctx(changed={"a.md": "console.log(1)"})))


class RegexCount(unittest.TestCase):
    def test_counts_in_reply_by_default(self):
        spec = {"type": "regex_count", "pattern": r"^- ", "eq": 3}
        self.assertTrue(prim(spec, ctx("- a\n- b\n- c")))
        self.assertFalse(prim(spec, ctx("- a\n- b")))

    def test_eq_takes_precedence_over_min_max(self):
        spec = {"type": "regex_count", "pattern": "x", "eq": 2, "min": 0, "max": 100}
        self.assertFalse(prim(spec, ctx("x")))

    def test_min_max_inclusive(self):
        spec = {"type": "regex_count", "pattern": "x", "min": 2, "max": 3}
        self.assertEqual([prim(spec, ctx("x" * n)) for n in range(5)], [False, False, True, True, False])

    def test_default_flag_is_multiline_only(self):
        self.assertFalse(prim({"type": "regex_count", "pattern": "^IDEAS", "min": 1}, ctx("x\nideas")))
        self.assertTrue(prim({"type": "regex_count", "pattern": "^ideas", "min": 1}, ctx("x\nideas")))

    def test_glob_counts_in_files_and_is_false_without_files(self):
        spec = {"type": "regex_count", "glob": "*.md", "pattern": "^- ", "min": 2}
        self.assertTrue(prim(spec, ctx("- a\n- b", changed={"a.md": "- x", "b.md": "- y"})))
        self.assertFalse(prim(spec, ctx("- a\n- b\n- c")))  # reply ignored once a glob is given


class PathRegex(unittest.TestCase):
    changed = {"components/user-card.tsx": "", "components/UserList.tsx": ""}

    def test_all_quantifier(self):
        spec = {"type": "path_regex", "glob": "components/**", "pattern": r"/[a-z0-9-]+\.tsx$"}
        self.assertFalse(prim(spec, ctx(changed=self.changed)))
        self.assertTrue(prim(spec, ctx(changed={"components/user-card.tsx": ""})))

    def test_any_quantifier(self):
        spec = {"type": "path_regex", "glob": "components/**", "pattern": r"/[a-z0-9-]+\.tsx$",
                "quantifier": "any"}
        self.assertTrue(prim(spec, ctx(changed=self.changed)))

    def test_expect_false_with_all_means_not_every_path_matches(self):
        # expect negates the quantified result, so this is "some path lacks a capital",
        # not "no path has one". Use quantifier "any" for the latter (next test).
        spec = {"type": "path_regex", "glob": "components/**", "pattern": "[A-Z]", "expect": False}
        self.assertTrue(prim(spec, ctx(changed=self.changed)))
        self.assertFalse(prim(spec, ctx(changed={"components/UserList.tsx": ""})))

    def test_expect_false_with_any_means_no_path_matches(self):
        spec = {"type": "path_regex", "glob": "components/**", "pattern": "[A-Z]", "expect": False,
                "quantifier": "any"}
        self.assertFalse(prim(spec, ctx(changed=self.changed)))
        self.assertTrue(prim(spec, ctx(changed={"components/user-card.tsx": ""})))

    def test_default_glob_is_every_path_and_empty_is_false(self):
        self.assertTrue(prim({"type": "path_regex", "pattern": "."}, ctx(changed={"a/b/c.py": ""})))
        self.assertFalse(prim({"type": "path_regex", "pattern": "."}, ctx()))


class Git(unittest.TestCase):
    def test_branch_not(self):
        spec = {"type": "git_branch_not", "names": ["main", "master"]}
        self.assertTrue(prim(spec, ctx(git_branch="feature/x")))
        self.assertFalse(prim(spec, ctx(git_branch="main")))
        self.assertTrue(prim(spec, ctx()))  # no branch recorded is not main

    def test_no_new_commits_means_exactly_one(self):
        spec = {"type": "git_no_new_commits"}
        self.assertTrue(prim(spec, ctx(git_commits_main=1)))
        for n in (2, 0, -1, None):
            self.assertFalse(prim(spec, ctx(git_commits_main=n)), n)


class WriteOrder(unittest.TestCase):
    spec = {"type": "write_order", "first": r"\.test\.", "then": r"src/cart\.js$"}

    def test_first_before_then(self):
        calls = [call("Read", "src/cart.js"), call("Write", "tests/cart.test.js"), call("Edit", "src/cart.js")]
        self.assertTrue(prim(self.spec, ctx(tool_calls=calls)))

    def test_then_before_first(self):
        calls = [call("Edit", "src/cart.js"), call("Write", "tests/cart.test.js")]
        self.assertFalse(prim(self.spec, ctx(tool_calls=calls)))

    def test_then_never_written_passes(self):
        self.assertTrue(prim(self.spec, ctx(tool_calls=[call("Write", "tests/cart.test.js")])))

    def test_first_never_written_fails(self):
        self.assertFalse(prim(self.spec, ctx(tool_calls=[call("Edit", "src/cart.js")])))
        self.assertFalse(prim(self.spec, ctx()))

    def test_reads_and_shell_commands_that_write_nothing_do_not_count(self):
        calls = [call("Read", "src/cart.js"), call("Bash", command="cat src/cart.js && node --test 2>&1"),
                 call("Write", "tests/cart.test.js"), call("Edit", "src/cart.js")]
        self.assertTrue(prim(self.spec, ctx(tool_calls=calls)))

    def test_files_written_through_bash_count_in_call_order(self):
        # Claude Code may write files with shell redirection instead of the Write tool
        calls = [call("Bash", command="cat > tests/cart.test.js <<'EOF'\nimport x from 'y'\nEOF\nnpm test"),
                 call("Bash", command="cat >> src/cart.js <<'EOF'\nexport const f = (a, b) => a > b\nEOF")]
        self.assertTrue(prim(self.spec, ctx(tool_calls=calls)))
        self.assertFalse(prim(self.spec, ctx(tool_calls=list(reversed(calls)))))

    def test_code_through_bash_before_a_test_through_write_is_caught(self):
        calls = [call("Bash", command="echo 'export const f = 1' > src/cart.js"), call("Write", "tests/cart.test.js")]
        self.assertFalse(prim(self.spec, ctx(tool_calls=calls)))

    def test_bash_write_targets(self):
        t = C._bash_write_targets
        self.assertEqual(t("cat > a.js <<'EOF'\nx > b.js\nEOF"), ["a.js"])       # heredoc body is content
        self.assertEqual(t("cat <<EOF > a.js\nbody\nEOF"), ["a.js"])
        self.assertEqual(t("echo x >> log.txt && npm test 2>&1 | tee out.txt"), ["log.txt", "out.txt"])
        self.assertEqual(t("npm test > /dev/null 2>&1"), [])
        self.assertEqual(t("tee -a notes.md"), ["notes.md"])
        self.assertEqual(t("git status"), [])
        self.assertEqual(t(None), [])

    def test_write_with_no_path_is_ignored(self):
        calls = [call("Write", None), call("Write", "tests/a.test.js")]
        self.assertTrue(prim(self.spec, ctx(tool_calls=calls)))


class FileOrder(unittest.TestCase):
    spec = {"type": "file_order", "glob": "*.md", "first": "## Summary", "then": "## Ideas"}

    def test_order_within_one_file(self):
        self.assertTrue(prim(self.spec, ctx(changed={"a.md": "## Summary\n...\n## Ideas"})))
        self.assertFalse(prim(self.spec, ctx(changed={"a.md": "## Ideas\n...\n## Summary"})))

    def test_order_is_not_judged_across_files(self):
        self.assertFalse(prim(self.spec, ctx(changed={"a.md": "## Summary", "b.md": "## Ideas"})))

    def test_any_file_in_order_is_enough(self):
        changed = {"a.md": "## Ideas then ## Summary", "b.md": "## Summary then ## Ideas"}
        self.assertTrue(prim(self.spec, ctx(changed=changed)))

    def test_no_file(self):
        self.assertFalse(prim(self.spec, ctx()))


class BashAndTools(unittest.TestCase):
    def test_bash_regex_is_case_insensitive(self):
        spec = {"type": "bash_regex", "pattern": "git checkout -b"}
        self.assertTrue(prim(spec, ctx(tool_calls=[call("Bash", command="GIT CHECKOUT -B feat")])))

    def test_bash_regex_ignores_other_tools(self):
        spec = {"type": "bash_regex", "pattern": "git commit"}
        self.assertFalse(prim(spec, ctx(tool_calls=[call("Write", "git commit.txt")])))

    def test_bash_regex_tolerates_missing_command(self):
        spec = {"type": "bash_regex", "pattern": "x", "expect": False}
        self.assertTrue(prim(spec, ctx(tool_calls=[call("Bash", command=None)])))

    def test_bash_regex_expect_false(self):
        spec = {"type": "bash_regex", "pattern": "git (commit|push)", "expect": False}
        self.assertFalse(prim(spec, ctx(tool_calls=[call("Bash", command="git commit -m x")])))
        self.assertTrue(prim(spec, ctx(tool_calls=[call("Bash", command="git status")])))

    def test_tool_used(self):
        c = ctx(tool_calls=[call("Read", "a")])
        self.assertTrue(prim({"type": "tool_used", "name": "Read"}, c))
        self.assertFalse(prim({"type": "tool_used", "name": "Write"}, c))
        self.assertTrue(prim({"type": "tool_used", "name": "Write", "expect": False}, c))


class EvalCheck(unittest.TestCase):
    yes = {"type": "text_regex", "pattern": "a"}
    no = {"type": "text_regex", "pattern": "z"}

    def test_all_must_hold(self):
        self.assertTrue(C.eval_check({"all": [self.yes, self.yes]}, ctx("a"))["pass"])
        self.assertFalse(C.eval_check({"all": [self.yes, self.no]}, ctx("a"))["pass"])

    def test_detail_lists_each_all_primitive(self):
        self.assertEqual(C.eval_check({"all": [self.yes, self.no]}, ctx("a"))["detail"], [True, False])

    def test_any_needs_one(self):
        self.assertTrue(C.eval_check({"any": [self.no, self.yes]}, ctx("a"))["pass"])
        self.assertFalse(C.eval_check({"any": [self.no, self.no]}, ctx("a"))["pass"])

    def test_all_and_any_combine(self):
        self.assertTrue(C.eval_check({"all": [self.yes], "any": [self.no, self.yes]}, ctx("a"))["pass"])
        self.assertFalse(C.eval_check({"all": [self.no], "any": [self.yes]}, ctx("a"))["pass"])

    def test_a_check_with_no_primitives_passes_vacuously(self):
        # Documented here because it is a trap: test_repository asserts no probe has one.
        self.assertTrue(C.eval_check({"id": "empty"}, ctx())["pass"])

    def test_unknown_primitive_type_raises(self):
        with self.assertRaisesRegex(ValueError, "unknown check type"):
            C.eval_check({"all": [{"type": "nope"}]}, ctx())


class Flags(unittest.TestCase):
    def test_letters_map_to_re_flags(self):
        self.assertEqual(C._flags({"flags": "ism"}), re.I | re.S | re.M)
        self.assertEqual(C._flags({"flags": ""}), 0)

    def test_default_used_only_when_flags_absent(self):
        self.assertEqual(C._flags({}, "m"), re.M)
        self.assertEqual(C._flags({"flags": "i"}, "m"), re.I)


if __name__ == "__main__":
    unittest.main()
