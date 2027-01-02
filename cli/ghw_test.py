"""Behavior tests for ghw, the one command on the shared Verb grammar.

What every Wrapper does alike is tested in lib/verb_command_test.py and
lib/verbs_test.py; here the real executable runs as a child process, with
no HOME, no gh, and no network, so a call that wrongly got past parsing
has nothing to act on.

Run from the cli/ directory:
    python3 -m unittest discover -s . -p '*_test.py'
"""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import verbs  # noqa: E402

_SCRIPT = Path(__file__).resolve().parent / "ghw"
_ABSENT = "/tmp/claude/ghw-test-absent"  # never created
_SKILL_LINE = "Agents, load /use-github immediately."


def _ghw(*arguments: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(_SCRIPT), *arguments],
        env={"HOME": _ABSENT, "PATH": _ABSENT},
        capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=30)


class GhwTest(unittest.TestCase):
    def assert_page(self, words, title: str) -> str:
        result = _ghw("help", *words)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        self.assertEqual(result.stdout.splitlines()[0], title)
        self.assertEqual(result.stdout.splitlines()[-1], _SKILL_LINE)
        return result.stdout

    def assert_refused(self, arguments, *lines: str) -> None:
        result = _ghw(*arguments)
        self.assertEqual((result.returncode, result.stdout), (2, ""))
        self.assertEqual(result.stderr.splitlines(), [*lines, _SKILL_LINE])

    def test_help_prints_a_page_for_the_wrapper_a_group_and_a_verb(self):
        group = "a Verb Group, which runs nothing itself"
        for words, title in (
            ((), "`ghw`: a Wrapper, whose Verbs are below"),
            (("help",), "`ghw help`: a Verb"),
            (("issue",), f"`ghw issue`: {group}"),
            (("issue", "any"), f"`ghw issue any`: {group}"),
            (("tracker",), f"`ghw tracker`: {group}"),
            (("issue", "close"), "`ghw issue close`: a Verb"),
        ):
            with self.subTest(words=words):
                self.assert_page(words, title)

    def test_every_verb_is_listed_in_help_and_none_is_omitted(self):
        wrapper = self.assert_page(
            (), "`ghw`: a Wrapper, whose Verbs are below")
        self.assertNotIn("What ghw omits", wrapper)
        twins = _ghw("help", "issue", "any").stdout
        for row in verbs.VERBS:
            with self.subTest(verb=row.name):
                page = twins if row.is_twin else wrapper
                self.assertTrue(
                    f"`{row.name}`" in page or row.usage("ghw") in page)

    def test_a_word_it_does_not_know_gets_the_close_words(self):
        error = "error: `ghw issue` has no word 'clos'; close to it: close"
        self.assert_refused(("issue", "clos"), error)
        self.assert_refused(("help", "issue", "clos"), error)

    def test_a_call_that_names_no_verb_is_pointed_to_help(self):
        self.assert_refused(
            (), "error: `ghw` needs a Verb: it runs nothing",
            "help: ghw help")
        self.assert_refused(
            ("issue",),
            "error: `ghw issue` is a Verb Group, not a Verb: it runs nothing",
            "help: ghw help issue")

    def test_a_flag_before_the_verb_is_pointed_to_help(self):
        for arguments, level in ((("--help",), "ghw help"),
                                 (("--json", "help"), "ghw help"),
                                 (("issue", "--help"), "ghw help issue")):
            with self.subTest(arguments=arguments):
                flag = next(a for a in arguments if a.startswith("-"))
                self.assert_refused(
                    arguments,
                    f"error: no flag comes before the Verb: {flag!r} is where "
                    "a word of the Verb's name goes", f"help: {level}")

    def test_help_as_a_flag_after_a_verb_is_pointed_to_help(self):
        result = _ghw("help", "--help")
        self.assertEqual((result.returncode, result.stdout), (2, ""))
        self.assertIn("\nhelp: ghw help", result.stderr)

    def test_a_verb_not_built_yet_says_so(self):
        unbuilt = verbs.declared("ghw").unbuilt
        for name, issue in unbuilt.items():
            # With and without arguments: the answer is the same.
            for rest in ((), ("--help",)):
                with self.subTest(verb=name, rest=rest):
                    self.assert_refused(
                        (*name.split(), *rest),
                        f"error: `ghw {name}` is not built yet: Issue {issue} "
                        "builds it", f"help: ghw help {name}")

    def test_a_twin_not_built_yet_waits_on_its_default_verbs_issue(self):
        unbuilt = verbs.declared("ghw").unbuilt
        for row in verbs.VERBS:
            if row.is_twin and row.name in unbuilt:
                with self.subTest(verb=row.name):
                    self.assertEqual(unbuilt[row.name],
                                     unbuilt.get(row.default))


if __name__ == "__main__":
    unittest.main()
