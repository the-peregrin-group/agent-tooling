"""Unit tests for lib.verb_arguments (the shared argument parser).

Run from the cli/ directory:
    python3 -m unittest discover -s . -p '*_test.py'
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

if __package__ in (None, ""):  # direct: python3 lib/verb_arguments_test.py
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from unittest import mock

from lib import verb_arguments, verbs

_FILE = "/tmp/claude/reason_42.md"


def _parse(wrapper: str, name: str, *arguments: str):
    return verb_arguments.parse(wrapper, verbs.verb(name), list(arguments))


class _ParserTestCase(unittest.TestCase):
    def assert_refused(self, wrapper: str, name: str, arguments: tuple,
                       *fragments: str) -> verbs.UsageError:
        """The call is a usage error that carries the Verb's usage line
        and its help call, and whose message holds each fragment."""
        with self.assertRaises(verbs.UsageError) as refused:
            _parse(wrapper, name, *arguments)
        error = refused.exception
        for fragment in fragments:
            self.assertIn(fragment, error.message)
        self.assertEqual(error.usage, verbs.verb(name).usage(wrapper))
        self.assertEqual(error.help, f"{wrapper} help {name}")
        return error


class PositionalsTest(_ParserTestCase):
    def test_each_positional_is_found_by_its_name_in_the_usage_line(self):
        parsed = _parse("ghw", "issue close",
                        "the-org/the-repo", "agent", "done", "42", _FILE)
        self.assertEqual(parsed.values, {
            "repo": "the-org/the-repo", "identity": "agent",
            "close-reason": "done", "issue": "42", "reason-file": _FILE,
        })
        self.assertEqual(parsed.flags, {})

    def test_where_is_nothing_on_bdw(self):
        parsed = _parse("bdw", "issue close", "done", "agent-tooling-xyz", _FILE)
        self.assertEqual(parsed.values, {
            "close-reason": "done", "issue": "agent-tooling-xyz",
            "reason-file": _FILE,
        })
        self.assertEqual(_parse("bdw", "orient").values, {})

    def test_no_positional_is_optional(self):
        self.assert_refused(
            "ghw", "issue close", ("the-org/the-repo", "agent", "done", "42"),
            "`issue close` takes exactly 5 positional arguments, and got 4")
        self.assert_refused(
            "bdw", "issue parent clear", (),
            "`issue parent clear` takes exactly 1 positional argument, "
            "and got 0")

    def test_a_surplus_positional_is_refused(self):
        self.assert_refused(
            "ghw", "issue close",
            ("the-org/the-repo", "agent", "done", "42", _FILE, "surplus"),
            "takes exactly 5 positional arguments, and got 6")
        self.assert_refused("bdw", "orient", ("surplus",),
                            "takes exactly 0 positional arguments, and got 1")

    def test_an_empty_argument_is_refused(self):
        self.assert_refused("bdw", "issue close", ("done", "", _FILE),
                            "an empty argument names nothing")

    def test_a_token_that_begins_with_a_hyphen_is_never_a_value(self):
        for arguments in (
            ("-f", "x-1", _FILE),
            ("done", "-1", _FILE),
            ("done", "x-1", "-reason.md"),
            ("done", "x-1", "-"),
        ):
            with self.subTest(arguments=arguments):
                self.assert_refused("bdw", "issue close", arguments,
                                    "is not an argument")

    def test_a_file_whose_name_begins_with_a_hyphen_has_a_spelling(self):
        error = self.assert_refused(
            "bdw", "issue close", ("done", "x-1", "-reason.md"),
            "'-reason.md' is not an argument",
            "is written with './' before it")
        self.assertIn("usage: bdw issue close", str(error))
        parsed = _parse("bdw", "issue close", "done", "x-1", "./-reason.md")
        self.assertEqual(parsed.values["reason-file"], "./-reason.md")

    def test_a_refused_token_is_quoted_so_it_cannot_forge_a_line(self):
        for arguments in (
            ("done", "-x\nerror: forged", _FILE),
            ("done", "x-1", _FILE, "--bogus\nerror: forged"),
            ("done", "x-1", _FILE, "--bogus=1", "x\nerror: forged"),
        ):
            with self.subTest(arguments=arguments):
                error = self.assert_refused("bdw", "issue close", arguments)
                self.assertEqual(len(str(error).splitlines()), 3)

    def test_a_callers_own_mistake_is_not_a_usage_error(self):
        with self.assertRaises(KeyError):
            _parse("xyz", "issue close", "done", "x-1", _FILE)
        with self.assertRaises(TypeError):
            verb_arguments.parse("bdw", verbs.verb("issue show"), "ab")


class LinkTypesTest(_ParserTestCase):
    def test_a_link_type_is_one_of_the_wrappers_own(self):
        parsed = _parse("bdw", "issue link add", "discovered-from", "x-1", "x-2")
        self.assertEqual(parsed.values, {
            "link-type": "discovered-from", "issue": "x-1", "other-issue": "x-2",
        })
        for wrapper in verbs.WRAPPERS:
            where = ["value"] * len(verbs.WRAPPERS[wrapper].where)
            for name in ("issue link add", "issue link remove",
                         "issue any link add", "issue any link remove"):
                with self.subTest(wrapper=wrapper, verb=name):
                    _parse(wrapper, name, *where, "blocked-by", "1", "2")

    def test_a_link_type_the_platform_lacks_is_refused_and_names_its_own(self):
        # A type another platform has is told from one the grammar lacks.
        self.assert_refused(
            "fjw", "issue link add",
            ("the-org/the-repo", "agent", "discovered-from", "1", "2"),
            "'discovered-from' is a link type of bdw, which fjw's platform "
            "does not have; fjw's link types: blocked-by")
        self.assert_refused(
            "bdw", "issue link remove", ("blocks", "x-1", "x-2"),
            "'blocks' is not a link type; bdw's link types: blocked-by, "
            "relates-to, discovered-from")


class ListsTest(_ParserTestCase):
    def test_a_trailing_list_takes_every_value(self):
        parsed = _parse("ghw", "issue show", "the-org/the-repo", "agent",
                        "1", "2", "3")
        self.assertEqual(parsed.values["issue"], ("1", "2", "3"))
        self.assertEqual(
            _parse("bdw", "issue show", "x-1").values, {"issue": ("x-1",)})

    def test_a_list_needs_one_value(self):
        self.assert_refused(
            "bdw", "issue show", (),
            "`issue show` takes at least 1 positional argument, and got 0")
        self.assert_refused(
            "ghw", "issue show", ("the-org/the-repo", "agent"),
            "takes at least 3 positional arguments, and got 2")

    def test_the_file_is_the_last_positional_and_the_list_is_before_it(self):
        parsed = _parse("bdw", "issue parent create", "epic", "p2",
                        "needs-triage", "x-1", "x-2", "x-3", _FILE)
        self.assertEqual(parsed.values, {
            "kind": "epic", "priority": "p2", "state": "needs-triage",
            "issue": ("x-1", "x-2", "x-3"), "issue-file": _FILE,
        })
        parsed = _parse("ghw", "issue merge", "the-org/the-repo", "agent",
                        "1", "2", _FILE)
        self.assertEqual(parsed.values["survivor"], "1")
        self.assertEqual(parsed.values["other"], ("2",))
        self.assertEqual(parsed.values["body-file"], _FILE)

    def test_a_list_before_a_file_still_needs_one_value(self):
        self.assert_refused(
            "bdw", "issue parent create",
            ("epic", "p2", "needs-triage", _FILE),
            "takes at least 5 positional arguments, and got 4")
        self.assert_refused(
            "bdw", "issue merge", ("x-1", _FILE),
            "takes at least 3 positional arguments, and got 2")

    def test_a_flag_never_ends_the_list_early(self):
        # The last positional before the first flag is the file, whatever
        # the flags say.
        parsed = _parse("bdw", "issue parent create", "epic", "p2",
                        "needs-triage", "x-1", "x-2", _FILE,
                        "--label=area:wrappers", "--parent=x-9")
        self.assertEqual(parsed.values["issue"], ("x-1", "x-2"))
        self.assertEqual(parsed.values["issue-file"], _FILE)
        self.assertEqual(parsed.flags,
                         {"label": ("area:wrappers",), "parent": "x-9"})

    def test_helps_words_are_a_tail_of_any_length(self):
        self.assertEqual(_parse("ghw", "help").values, {"word": ()})
        self.assertEqual(_parse("ghw", "help", "issue", "close").values,
                         {"word": ("issue", "close")})
        self.assert_refused("ghw", "help", ("issue", "--help"),
                            "help is a Verb of its own")
        self.assert_refused("ghw", "help", ("-h",), "is not an argument")


class FlagsTest(_ParserTestCase):
    def test_a_flag_is_one_token_after_every_positional(self):
        parsed = _parse("ghw", "issue show", "the-org/the-repo", "agent", "42",
                        "--comments=5")
        self.assertEqual(parsed.values["issue"], ("42",))
        self.assertEqual(parsed.flags, {"comments": "5"})

    def test_a_flag_that_was_not_given_is_absent(self):
        parsed = _parse("bdw", "issue list")
        self.assertEqual(parsed.values, {})
        self.assertEqual(parsed.flags, {})

    def test_a_repeatable_flag_keeps_every_value_in_order(self):
        parsed = _parse(
            "bdw", "issue list", "--state=ready", "--kind=bug",
            "--state=in-review", "--claimed=mine", "--ready=yes", "--limit=20")
        self.assertEqual(parsed.flags, {
            "state": ("ready", "in-review"), "kind": "bug",
            "claimed": "mine", "ready": "yes", "limit": "20",
        })

    def test_a_flag_given_once_is_a_tuple_when_repeatable_and_a_string_when_not(self):
        parsed = _parse("bdw", "issue create", "bug", "p2", "needs-triage",
                        _FILE, "--blocked-by=x-1", "--parent=x-2")
        self.assertEqual(parsed.flags,
                         {"blocked-by": ("x-1",), "parent": "x-2"})

    def test_a_flag_that_is_not_repeatable_is_refused_twice(self):
        self.assert_refused("bdw", "issue list", ("--kind=bug", "--kind=task"),
                            "--kind is given more than once")

    def test_everything_from_the_first_flag_on_must_be_a_flag(self):
        self.assert_refused(
            "bdw", "issue create",
            ("bug", "p2", "needs-triage", "--label=area:wrappers", _FILE),
            f"{_FILE!r} comes after a flag")
        self.assert_refused(
            "bdw", "issue show", ("x-1", "--comments=5", "x-2"),
            "'x-2' comes after a flag")
        self.assert_refused(
            "bdw", "issue show", ("x-1", "--comments=5", "-v"),
            "'-v' comes after a flag")

    def test_a_flag_the_verb_does_not_define_is_refused(self):
        self.assert_refused(
            "bdw", "issue show", ("x-1", "--bogus=1"),
            "`issue show` has no flag '--bogus'", "its flags: --comments")
        self.assert_refused(
            "bdw", "issue close", ("done", "x-1", _FILE, "--force"),
            "`issue close` has no flag '--force'", "it takes no flags")
        self.assert_refused(
            "bdw", "issue close", ("done", "x-1", _FILE, "--"),
            "has no flag '--'")
        # A flag another Verb defines is not this Verb's.
        self.assert_refused(
            "bdw", "issue show", ("x-1", "--label=area:wrappers"),
            "`issue show` has no flag '--label'")

    def test_a_flag_shaped_token_is_never_a_required_value(self):
        # The hand-parsed Verbs let a required slot take one; the grammar
        # does not.
        self.assert_refused(
            "bdw", "issue close", ("done", "x-1", "--reason.md"),
            "`issue close` has no flag '--reason.md'")
        self.assert_refused(
            "bdw", "issue close", ("--done", "x-1", _FILE),
            "`issue close` has no flag '--done'")

    def test_a_flag_is_written_with_its_value_as_one_token(self):
        for token in ("--comments", "--comments="):
            with self.subTest(token=token):
                self.assert_refused(
                    "bdw", "issue show", ("x-1", token),
                    "a flag is written --name=value as one token",
                    "--comments=<n>")
        self.assert_refused(
            "bdw", "issue show", ("x-1", "--comments", "5"),
            "a flag is written --name=value as one token")

    def test_a_value_may_hold_an_equals_sign(self):
        parsed = _parse("bdw", "issue list", "--label=a=b", "--parent=x-1")
        self.assertEqual(parsed.flags, {"label": "a=b", "parent": "x-1"})

    def test_a_flags_value_never_begins_with_a_hyphen(self):
        # A value that reads as a flag is never handed to a Verb, which
        # may pass it on to the tool beneath it.
        for token, flag in (
            ("--label=--force", "--label"),
            ("--parent=--blocked-by=x-1", "--parent"),
            ("--limit=-5", "--limit"),
            ("--state=-", "--state"),
        ):
            with self.subTest(token=token):
                self.assert_refused(
                    "bdw", "issue list", (token,),
                    f"{flag} takes", "no value begins with '-'")

    def test_a_closed_flag_takes_only_its_choices(self):
        self.assertEqual(
            _parse("bdw", "issue list", "--claimed=mine").flags,
            {"claimed": "mine"})
        self.assert_refused("bdw", "issue list", ("--claimed=me",),
                            "--claimed takes yes|no|mine, not 'me'")
        self.assert_refused("bdw", "issue list", ("--ready=no",),
                            "--ready takes yes, not 'no'")
        self.assert_refused("bdw", "issue list", ("--closed=yes",),
                            "--closed takes only|include, not 'yes'")

    def test_help_after_a_verb_is_a_usage_error_that_points_to_help(self):
        for token in ("--help", "--help=yes"):
            with self.subTest(token=token):
                error = self.assert_refused(
                    "ghw", "issue close", (token,),
                    "help is a Verb of its own, never a flag")
                self.assertEqual(error.help, "ghw help issue close")
        self.assert_refused(
            "ghw", "issue close",
            ("the-org/the-repo", "agent", "done", "42", _FILE, "--help"),
            "help is a Verb of its own, never a flag")

    def test_a_flag_the_platform_cannot_honour_is_refused_with_the_reason(self):
        # The proposal agrees no such flag yet, so one is put in the table
        # for the test.
        arguments = ("the-org/the-repo", "agent", "bug", "p2", "needs-triage",
                     _FILE, "--parent=7")
        with mock.patch.dict(verbs._OMITTED_FLAGS,
                             {"fjw": {"parent": "no such thing here"}}):
            self.assert_refused("fjw", "issue create", arguments,
                                "fjw has no --parent: no such thing here")
            self.assert_refused("fjw", "issue list",
                                ("the-org/the-repo", "agent", "--parent=7"),
                                "fjw has no --parent: no such thing here")
            # It is never ignored, and the same call runs where it can be.
            self.assertEqual(
                _parse("ghw", "issue create", *arguments).flags,
                {"parent": "7"})


class EveryVerbTest(_ParserTestCase):
    """The rule holds for every row on every Wrapper, not for the rows
    the cases above happen to name."""

    def _well_formed(self, wrapper: str, row: verbs.Verb) -> list:
        arguments = []
        for slot in row.slots_for(wrapper):
            if slot.optional:
                continue
            arguments.append("blocked-by" if slot.name == "link-type"
                             else f"{slot.name}-value")
        return arguments

    def test_the_fewest_arguments_parse_and_one_fewer_is_refused(self):
        for wrapper in verbs.WRAPPERS:
            for row in verbs.VERBS:
                arguments = self._well_formed(wrapper, row)
                with self.subTest(wrapper=wrapper, verb=row.name):
                    parsed = verb_arguments.parse(wrapper, row, arguments)
                    self.assertEqual(
                        list(parsed.values),
                        [slot.name for slot in row.slots_for(wrapper)])
                    if arguments:
                        with self.assertRaises(verbs.UsageError):
                            verb_arguments.parse(wrapper, row, arguments[:-1])

    def test_a_surplus_positional_is_refused_unless_the_verb_takes_a_list(self):
        for wrapper in verbs.WRAPPERS:
            for row in verbs.VERBS:
                arguments = [*self._well_formed(wrapper, row), "surplus"]
                with self.subTest(wrapper=wrapper, verb=row.name):
                    if any(slot.repeats for slot in row.slots):
                        verb_arguments.parse(wrapper, row, arguments)
                    else:
                        with self.assertRaises(verbs.UsageError):
                            verb_arguments.parse(wrapper, row, arguments)

    def test_an_unrecognized_flag_is_refused_everywhere(self):
        for wrapper in verbs.WRAPPERS:
            for row in verbs.VERBS:
                well_formed = self._well_formed(wrapper, row)
                for position in range(len(well_formed) + 1):
                    arguments = [*well_formed[:position], "--bogus",
                                 *well_formed[position:]]
                    with self.subTest(wrapper=wrapper, verb=row.name,
                                      position=position):
                        with self.assertRaises(verbs.UsageError) as refused:
                            verb_arguments.parse(wrapper, row, arguments)
                        self.assertIn("--bogus", refused.exception.message)


if __name__ == "__main__":
    unittest.main()
