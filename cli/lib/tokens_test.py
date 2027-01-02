"""Unit tests for lib.tokens (the token of a Tracker Schema name).

Run from the cli/ directory:
    python3 -m unittest discover -s . -p '*_test.py'
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

if __package__ in (None, ""):  # direct invocation: python3 lib/tokens_test.py
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib import tokens


class TokenOfTest(unittest.TestCase):
    def test_the_grammars_own_examples(self):
        # docs/projects/verb-grammar/proposal.md, "Arguments and flags".
        for name, token in (
            ("In review", "in-review"),
            ("Needs Eng Design", "needs-eng-design"),
            ("P1", "p1"),
            ("area:wrappers", "area:wrappers"),
        ):
            with self.subTest(name=name):
                self.assertEqual(tokens.token_of(name), token)

    def test_the_four_marks_a_label_name_uses_are_kept(self):
        self.assertEqual(tokens.token_of("scope/Value_1.2:x"), "scope/value_1.2:x")

    def test_a_run_of_other_characters_is_one_hyphen(self):
        for name, token in (
            ("Won't  fix", "won-t-fix"),
            ("a - b", "a-b"),
            ("a--b", "a-b"),
            ("needs\ttriage\n", "needs-triage"),
            ("50% done!", "50-done"),
            ("C++ & Rust", "c-rust"),
        ):
            with self.subTest(name=name):
                self.assertEqual(tokens.token_of(name), token)

    def test_no_hyphen_is_left_at_either_end(self):
        for name in (" Done ", "-done-", "(done)", "--done", "done?"):
            with self.subTest(name=name):
                self.assertEqual(tokens.token_of(name), "done")

    def test_only_ascii_letters_are_letters(self):
        # Not even one that lowercases to an ASCII letter: the Kelvin sign
        # (U+212A) lowercases to 'k' under str.lower().
        self.assertEqual(tokens.token_of("\u212a1"), "1")
        self.assertEqual(tokens.token_of("Café au lait"), "caf-au-lait")
        self.assertEqual(tokens.token_of("État"), "tat")

    def test_a_name_with_nothing_to_keep_has_an_empty_token(self):
        for name in ("", "   ", "---", "!?", "\u2713"):
            with self.subTest(name=name):
                self.assertEqual(tokens.token_of(name), "")

    def test_a_token_holds_nothing_a_shell_treats_specially(self):
        hostile = "a b\tc'd\"e$f`g\\h;i|j&k(l)m<n>o*p?q[r]s{t}u~v!w#x=y%z^,+@"
        self.assertRegex(tokens.token_of(hostile), r"^[a-z0-9._:/-]+$")

    def test_a_token_is_its_own_token(self):
        for name in ("In review", "area:wrappers", "A  b--C", " x/y "):
            with self.subTest(name=name):
                token = tokens.token_of(name)
                self.assertEqual(tokens.token_of(token), token)

    def test_is_token(self):
        for value in ("in-review", "p1", "area:wrappers", "a/b_c.d"):
            with self.subTest(value=value):
                self.assertTrue(tokens.is_token(value))
        for value in ("", "In review", "in review", "P1", "-x", "x-", "a--b"):
            with self.subTest(value=value):
                self.assertFalse(tokens.is_token(value))


class IndexTest(unittest.TestCase):
    def test_each_name_is_found_by_its_token(self):
        known = tokens.index(["Needs Triage", "In review", "Done"])
        self.assertEqual(
            known.names,
            {"needs-triage": "Needs Triage", "in-review": "In review",
             "done": "Done"},
        )
        self.assertEqual(known.shared, {})
        self.assertEqual(known.empty, ())

    def test_two_names_with_one_token_are_a_problem_and_name_nothing(self):
        known = tokens.index(["In review", "in-review", "Done", "IN  REVIEW"])
        self.assertEqual(known.names, {"done": "Done"})
        self.assertEqual(
            known.shared,
            {"in-review": ("In review", "in-review", "IN  REVIEW")},
        )

    def test_a_name_whose_token_is_empty_is_a_problem(self):
        known = tokens.index(["Done", "!!", ""])
        self.assertEqual(known.names, {"done": "Done"})
        self.assertEqual(known.empty, ("!!", ""))

    def test_a_name_given_twice_counts_once(self):
        known = tokens.index(["Done", "Done"])
        self.assertEqual(known.names, {"done": "Done"})
        self.assertEqual(known.shared, {})


class NameForTest(unittest.TestCase):
    def setUp(self):
        self.states = tokens.index(
            ["Needs Triage", "In review", "Blocked", "blocked!"])

    def test_the_token_names_the_value(self):
        self.assertEqual(
            tokens.name_for("in-review", self.states, "Issue State"),
            "In review",
        )

    def test_the_name_itself_is_refused_and_the_refusal_names_the_token(self):
        for spelling in ("In review", "in review", "IN-REVIEW", "In  review"):
            with self.subTest(spelling=spelling):
                with self.assertRaises(tokens.TokenError) as refused:
                    tokens.name_for(spelling, self.states, "Issue State")
                self.assertIn("write 'in-review'", str(refused.exception))
                self.assertIn(repr(spelling), str(refused.exception))

    def test_an_unknown_value_is_refused_with_the_tokens_there_are(self):
        with self.assertRaises(tokens.TokenError) as refused:
            tokens.name_for("in-progress", self.states, "Issue State")
        message = str(refused.exception)
        self.assertIn("no Issue State has the token 'in-progress'", message)
        self.assertIn("in-review, needs-triage", message)
        # A token two names share is not offered: it names neither.
        self.assertNotIn("blocked", message)

    def test_a_token_two_names_share_is_refused_and_names_both(self):
        for value in ("blocked", "Blocked"):
            with self.subTest(value=value):
                with self.assertRaises(tokens.TokenError) as refused:
                    tokens.name_for(value, self.states, "label")
                message = str(refused.exception)
                self.assertIn("'Blocked'", message)
                self.assertIn("'blocked!'", message)

    def test_an_empty_set_says_so(self):
        with self.assertRaises(tokens.TokenError) as refused:
            tokens.name_for("x", tokens.index([]), "label")
        self.assertIn("the tokens are: none", str(refused.exception))


if __name__ == "__main__":
    unittest.main()
