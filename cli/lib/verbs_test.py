"""Unit tests for lib.verbs (the shared Verb table).

Three things are held here: the table to the proposal that agrees each
row, the table to the grammar's own rules, and every Wrapper to the
table.

Run from the cli/ directory:
    python3 -m unittest discover -s . -p '*_test.py'
"""

from __future__ import annotations

import re
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

if __package__ in (None, ""):  # direct invocation: python3 lib/verbs_test.py
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib import verbs

PROPOSAL = (Path(__file__).resolve().parents[2]
            / "docs" / "projects" / "verb-grammar" / "proposal.md")

# A row of one of the proposal's Verb tables: | `name` | `usage` | act |
_TABLE_ROW = re.compile(r"^\| `([^`]+)` \| `([^`]+)` \| ([^|]+?) \|$")
_BACKTICKED = re.compile(r"`([^`]+)`")


def _proposal_section(heading: str) -> str:
    """The text of the proposal from `heading` to the next heading of the
    same or a higher level."""
    text = PROPOSAL.read_text(encoding="utf-8")
    level = heading.split(" ", 1)[0]
    start = text.index(f"\n{heading}\n")
    following = re.compile(rf"^#{{1,{len(level)}}} ", re.MULTILINE)
    end = following.search(text, start + len(heading) + 2)
    return text[start:end.start() if end else len(text)]


def _proposal_rows() -> dict:
    """Every row of the proposal's Verb tables: name -> (usage, act)."""
    rows = {}
    for line in _proposal_section("## The Verbs").splitlines():
        match = _TABLE_ROW.match(line)
        if match:
            rows[match.group(1)] = (match.group(2), match.group(3))
    return rows


def _proposal_twins() -> list:
    """The twins the proposal lists under `issue any`, each
    `a b x|y` written out as `a b x` and `a b y`."""
    section = _proposal_section("### `issue any`: acting on any Issue")
    listing = section.split("makes no such check:", 1)[1].split("\n\n")[1]
    twins = []
    for item in _BACKTICKED.findall(" ".join(listing.split())):
        *words, last = item.split()
        twins.extend(" ".join([*words, choice]) for choice in last.split("|"))
    return twins


class TableAgreesWithTheProposalTest(unittest.TestCase):
    """A new Verb is a new row, agreed in the proposal first."""

    def test_every_default_row_is_the_proposals_row(self):
        expected = _proposal_rows()
        self.assertEqual(len(expected), 34, "the proposal's tables moved")
        actual = {}
        for row in verbs.VERBS:
            if row.is_twin:
                continue
            usage = row.usage_line
            if row.name == "issue list":
                # The one usage line that stands for its flags.
                usage += " [filters]"
            actual[row.name] = (usage, row.kind_of_act)
        self.assertEqual(actual, expected)

    def test_the_twins_are_the_ones_the_proposal_lists(self):
        expected = _proposal_twins()
        actual = [row.name for row in verbs.VERBS if row.is_twin]
        self.assertEqual(len(expected), 23, "the proposal's list moved")
        self.assertEqual(len(set(expected)), 23)
        self.assertEqual(sorted(actual), sorted(expected))

    def test_the_rows_come_in_the_proposals_order(self):
        defaults = [row.name for row in verbs.VERBS if not row.is_twin]
        self.assertEqual(defaults, list(_proposal_rows()))

    def test_the_filters_of_issue_list_are_the_proposals(self):
        section = _proposal_section("### `issue`: reading")
        item = section.split("- `issue list`", 1)[1].split("\n- ", 1)[0]
        flags = {name for name in re.findall(r"`--([a-z-]+)=", item)}
        self.assertEqual(
            flags, {flag.name for flag in verbs.verb("issue list").flags})
        self.assertEqual(
            [flag.name for flag in verbs.verb("issue list").flags
             if flag.repeatable],
            ["state"],
        )

    def test_the_flags_of_issue_create_are_the_proposals(self):
        section = _proposal_section("### `issue`: writing")
        item = section.split("- **`issue create`**", 1)[1].split("\n- ", 1)[0]
        self.assertEqual(
            re.findall(r"`--([a-z-]+)=`", item),
            [flag.name for flag in verbs.verb("issue create").flags],
        )
        self.assertEqual(
            {flag.name for flag in verbs.verb("issue create").flags
             if flag.repeatable},
            {"label", "blocked-by"},
        )

    def test_issue_parent_create_takes_the_flags_issue_create_takes(self):
        self.assertEqual(verbs.verb("issue parent create").flags,
                         verbs.verb("issue create").flags)


class TableKeepsTheGrammarsRulesTest(unittest.TestCase):
    def test_a_name_is_a_verb_or_a_verb_group_never_both(self):
        names = [row.words for row in verbs.VERBS]
        self.assertEqual(len(names), len(set(names)))
        for words in names:
            for other in names:
                if other is not words:
                    self.assertNotEqual(
                        other[:len(words)], words,
                        f"{' '.join(words)} is a Verb and a Verb Group")

    def test_the_grammar_covers_four_top_level_words(self):
        self.assertEqual(
            verbs.lookup("ghw", []).children,
            ("help", "orient", "issue", "tracker"),
        )

    def test_positionals_come_in_the_one_fixed_order(self):
        # Where the Verb acts; closed-set values; Issue IDs; file paths.
        for row in verbs.VERBS:
            if row.name == "help":
                continue  # the one exception: a tail of words
            with self.subTest(verb=row.name):
                ranks = [verbs.SLOT_ORDER.index(slot.kind)
                         for slot in row.slots]
                self.assertEqual(ranks, sorted(ranks))

    def test_every_verb_but_help_acts_somewhere(self):
        for row in verbs.VERBS:
            with self.subTest(verb=row.name):
                kinds = [slot.kind for slot in row.slots]
                if row.name == "help":
                    self.assertEqual(kinds, [verbs.WORD])
                else:
                    self.assertEqual(kinds[0], verbs.WHERE)
                    self.assertEqual(kinds.count(verbs.WHERE), 1)

    def test_no_positional_is_optional_but_helps_words(self):
        for row in verbs.VERBS:
            for slot in row.slots:
                with self.subTest(verb=row.name, slot=slot.name):
                    self.assertEqual(slot.optional, row.name == "help")

    def test_at_most_one_positional_repeats_and_only_a_file_follows_it(self):
        for row in verbs.VERBS:
            repeating = [position for position, slot in enumerate(row.slots)
                         if slot.repeats]
            with self.subTest(verb=row.name):
                self.assertLessEqual(len(repeating), 1)
                for slot in row.slots[repeating[0] + 1:] if repeating else ():
                    self.assertEqual(slot.kind, verbs.FILE)

    def test_a_word_that_reads_as_a_limit_binds_the_verb_to_a_read(self):
        for row in verbs.VERBS:
            if {"show", "list", "search", "plan", "help", "orient"} & set(row.words):
                with self.subTest(verb=row.name):
                    self.assertEqual(row.act, verbs.READ)
                    self.assertEqual(row.act_note, "")

    def test_every_act_is_one_of_the_four(self):
        for row in verbs.VERBS:
            with self.subTest(verb=row.name):
                self.assertIn(row.act, verbs.ACTS)

    def test_a_flag_is_defined_once_per_verb(self):
        for row in verbs.VERBS:
            names = [flag.name for flag in row.flags]
            with self.subTest(verb=row.name):
                self.assertEqual(len(names), len(set(names)))
                for name in names:
                    self.assertRegex(name, r"^[a-z][a-z-]*[a-z]$")
                    self.assertNotEqual(name, "help")

    def test_only_a_read_and_a_filing_take_flags(self):
        # The flags the grammar defines; a new one is agreed there first.
        self.assertEqual(
            sorted(row.name for row in verbs.VERBS if row.flags),
            ["issue any parent create", "issue create", "issue list",
             "issue parent create", "issue show"],
        )

    def test_a_closed_flag_lists_its_choices(self):
        choices = {flag.name: flag.choices
                   for flag in verbs.verb("issue list").flags if flag.choices}
        self.assertEqual(choices, {
            "claimed": ("yes", "no", "mine"),
            "human-input": ("yes", "no"),
            "closed": ("only", "include"),
            "ready": ("yes",),
        })


class TwinsTest(unittest.TestCase):
    def test_a_twin_is_its_default_verb_under_issue_any(self):
        for row in verbs.VERBS:
            if not row.is_twin:
                continue
            default = verbs.verb(row.default)
            with self.subTest(twin=row.name):
                self.assertEqual(
                    row.words, ("issue", "any", *default.words[1:]))
                self.assertEqual(row.slots, default.slots)
                self.assertEqual(row.flags, default.flags)
                self.assertEqual(row.kind_of_act, default.kind_of_act)
                self.assertTrue(default.has_twin)
                self.assertFalse(row.has_twin)

    def test_the_verbs_that_have_a_twin_are_the_ones_that_check(self):
        for row in verbs.VERBS:
            with self.subTest(verb=row.name):
                self.assertEqual(
                    row.checks_ownership,
                    f"issue any {' '.join(row.words[1:])}" in
                    {twin.name for twin in verbs.VERBS if twin.is_twin})

    def test_no_check_and_no_twin(self):
        # The reads, `issue create`, `issue comment add`, and `issue claim`.
        unchecked = {row.name for row in verbs.VERBS
                     if row.words[0] == "issue" and not row.is_twin
                     and not row.checks_ownership}
        self.assertEqual(unchecked, {
            "issue show", "issue list", "issue search", "issue create",
            "issue comment add", "issue claim",
        })

    def test_who_refuses_the_fallback_actor_id(self):
        refusing = {row.name for row in verbs.VERBS
                    if row.refuses_fallback_actor}
        checking = {row.name for row in verbs.VERBS if row.checks_ownership}
        self.assertEqual(refusing, checking | {"issue claim"})
        self.assertEqual(len(checking), 23)
        for row in verbs.VERBS:
            if row.is_twin or row.act == verbs.READ:
                self.assertFalse(row.refuses_fallback_actor, row.name)


class WrappersTest(unittest.TestCase):
    def test_the_three_wrappers(self):
        self.assertEqual(list(verbs.WRAPPERS), ["bdw", "ghw", "fjw"])
        for name, wrapper in verbs.WRAPPERS.items():
            self.assertEqual(wrapper.name, name)

    def test_where_is_the_repo_and_the_identity_on_a_forge_and_nothing_on_beads(self):
        close = verbs.verb("issue close")
        self.assertEqual(
            close.usage("ghw"),
            "ghw issue close <repo> <identity> <close-reason> <issue> "
            "<reason-file>",
        )
        self.assertEqual(
            close.usage("fjw"),
            "fjw issue close <repo> <identity> <close-reason> <issue> "
            "<reason-file>",
        )
        self.assertEqual(
            close.usage("bdw"),
            "bdw issue close <close-reason> <issue> <reason-file>",
        )
        self.assertEqual(verbs.verb("orient").usage("bdw"), "bdw orient")
        self.assertEqual(verbs.verb("help").usage("bdw"), "bdw help [<word>...]")

    def test_a_usage_line_shows_the_flags(self):
        self.assertEqual(
            verbs.verb("issue create").usage("bdw"),
            "bdw issue create <kind> <priority> <state> <issue-file> "
            "[--label=<label>]... [--parent=<issue>] [--blocked-by=<issue>]...",
        )
        self.assertEqual(
            verbs.verb("issue show").usage("ghw"),
            "ghw issue show <repo> <identity> <issue>... [--comments=<n>]",
        )
        self.assertIn("[--claimed=yes|no|mine]",
                      verbs.verb("issue list").usage("ghw"))

    def test_a_usage_line_leaves_out_a_flag_the_platform_cannot_honour(self):
        self.assertEqual(
            verbs.verb("issue create").usage("fjw"),
            "fjw issue create <repo> <identity> <kind> <priority> <state> "
            "<issue-file> [--label=<label>]... [--blocked-by=<issue>]...",
        )


class OmissionsTest(unittest.TestCase):
    def test_the_omissions_the_proposal_agrees(self):
        # "What differs by platform": bdw omits the comment edit and
        # delete Verbs, and fjw the `issue parent` Verbs.
        omitted = {
            wrapper: sorted(row.name for row in verbs.VERBS
                            if verbs.omission(wrapper, row))
            for wrapper in verbs.WRAPPERS
        }
        self.assertEqual(omitted, {
            "bdw": ["issue any comment delete", "issue any comment edit",
                    "issue comment delete", "issue comment edit"],
            "ghw": [],
            "fjw": ["issue any parent clear", "issue any parent create",
                    "issue any parent set", "issue parent clear",
                    "issue parent create", "issue parent set"],
        })

    def test_every_omission_names_a_row_and_a_wrapper_and_gives_a_reason(self):
        for wrapper, entries in verbs._OMITTED_VERBS.items():
            self.assertIn(wrapper, verbs.WRAPPERS)
            for names, reason in entries:
                self.assertTrue(reason.strip())
                for name in names:
                    with self.subTest(wrapper=wrapper, verb=name):
                        self.assertFalse(verbs.verb(name).is_twin)
        for wrapper, flags in verbs._OMITTED_FLAGS.items():
            self.assertIn(wrapper, verbs.WRAPPERS)
            for name, reason in flags.items():
                with self.subTest(wrapper=wrapper, flag=name):
                    self.assertTrue(reason.strip())
                    self.assertTrue(any(row.flag(name) for row in verbs.VERBS))

    def test_a_platform_with_no_sub_issues_cannot_honour_the_parent_flag(self):
        self.assertIsNotNone(verbs.flag_omission("fjw", "parent"))
        self.assertIsNone(verbs.flag_omission("fjw", "label"))
        self.assertIsNone(verbs.flag_omission("ghw", "parent"))
        self.assertIsNone(verbs.flag_omission("bdw", "parent"))


class WalkTest(unittest.TestCase):
    def test_the_leading_words_name_the_verb_and_the_rest_are_arguments(self):
        for argv, name, rest in (
            (["orient", "the-org/the-repo", "agent"], "orient",
             ["the-org/the-repo", "agent"]),
            (["issue", "close", "the-org/the-repo", "agent", "done", "42",
              "/tmp/claude/reason_42.md"], "issue close",
             ["the-org/the-repo", "agent", "done", "42",
              "/tmp/claude/reason_42.md"]),
            (["issue", "edit", "title", "r", "i", "42", "f"],
             "issue edit title", ["r", "i", "42", "f"]),
            (["issue", "any", "human-input", "clear", "r", "i", "42"],
             "issue any human-input clear", ["r", "i", "42"]),
            (["help"], "help", []),
            (["help", "issue", "close"], "help", ["issue", "close"]),
            (["tracker", "plan"], "tracker plan", []),
        ):
            with self.subTest(argv=argv):
                row, arguments = verbs.walk("ghw", argv)
                self.assertEqual(row.name, name)
                self.assertEqual(arguments, rest)

    def test_an_argument_never_changes_which_verb_runs(self):
        # A value that happens to be a keyword is a value once a Verb is
        # reached.
        row, arguments = verbs.walk("bdw", ["issue", "claim", "any", "close"])
        self.assertEqual(row.name, "issue claim")
        self.assertEqual(arguments, ["any", "close"])

    def test_every_row_is_reached_by_its_own_words(self):
        for row in verbs.VERBS:
            with self.subTest(verb=row.name):
                found, arguments = verbs.walk("ghw", [*row.words, "x"])
                self.assertIs(found, row)
                self.assertEqual(arguments, ["x"])

    def test_a_verb_group_cannot_be_run_and_points_to_its_help(self):
        for argv, message, help_call in (
            ([], "`ghw` needs a Verb", "ghw help"),
            (["issue"], "`ghw issue` is a Verb Group, not a Verb",
             "ghw help issue"),
            (["issue", "edit"], "`ghw issue edit` is a Verb Group",
             "ghw help issue edit"),
            (["issue", "any"], "`ghw issue any` is a Verb Group",
             "ghw help issue any"),
        ):
            with self.subTest(argv=argv):
                with self.assertRaises(verbs.UsageError) as refused:
                    verbs.walk("ghw", argv)
                self.assertIn(message, refused.exception.message)
                self.assertEqual(refused.exception.help, help_call)

    def test_no_flag_comes_before_the_verb(self):
        for argv, help_call in (
            (["--json", "issue", "list"], "ghw help"),
            (["issue", "--json", "list"], "ghw help issue"),
            (["issue", "--help"], "ghw help issue"),
            (["-h"], "ghw help"),
            (["issue", "edit", "-v", "title"], "ghw help issue edit"),
        ):
            with self.subTest(argv=argv):
                with self.assertRaises(verbs.UsageError) as refused:
                    verbs.walk("ghw", argv)
                self.assertIn("no flag comes before the Verb",
                              refused.exception.message)
                self.assertEqual(refused.exception.help, help_call)

    def test_a_mistyped_word_names_its_level_and_offers_the_close_words(self):
        with self.assertRaises(verbs.UsageError) as refused:
            verbs.walk("ghw", ["issue", "clos", "42"])
        self.assertEqual(
            refused.exception.message,
            "`ghw issue` has no word 'clos'; close to it: close")
        self.assertIsNone(refused.exception.help)

        with self.assertRaises(verbs.UsageError) as refused:
            verbs.walk("bdw", ["isue"])
        self.assertEqual(
            refused.exception.message,
            "`bdw` has no word 'isue'; close to it: issue")

    def test_a_word_close_to_nothing_points_to_that_levels_help(self):
        with self.assertRaises(verbs.UsageError) as refused:
            verbs.walk("fjw", ["issue", "label", "zzz"])
        self.assertEqual(refused.exception.message,
                         "`fjw issue label` has no word 'zzz'")
        self.assertEqual(refused.exception.help, "fjw help issue label")

    def test_a_verb_the_platform_omits_is_refused_with_the_reason(self):
        for wrapper, argv in (
            ("bdw", ["issue", "comment", "edit", "x-1", "c1", "f"]),
            ("bdw", ["issue", "any", "comment", "delete", "x-1", "c1"]),
            ("fjw", ["issue", "parent", "set", "r", "i", "1", "2"]),
            ("fjw", ["issue", "any", "parent", "create"]),
        ):
            with self.subTest(wrapper=wrapper, argv=argv):
                with self.assertRaises(verbs.UsageError) as refused:
                    verbs.walk(wrapper, argv)
                row = verbs.lookup(wrapper, argv[:4] if "any" in argv
                                   else argv[:3])
                self.assertIn(verbs.omission(wrapper, row),
                              refused.exception.message)
                self.assertIn(f"{wrapper} has no `{row.name}`",
                              refused.exception.message)
        # The same words run on a platform that can do them.
        row, _ = verbs.walk("ghw", ["issue", "comment", "edit"])
        self.assertEqual(row.name, "issue comment edit")

    def test_the_text_a_wrapper_prints(self):
        with self.assertRaises(verbs.UsageError) as refused:
            verbs.walk("ghw", ["issue"])
        self.assertEqual(
            str(refused.exception),
            "error: `ghw issue` is a Verb Group, not a Verb: it runs "
            "nothing\nhelp: ghw help issue",
        )


class LookupTest(unittest.TestCase):
    def test_words_name_a_verb_or_a_verb_group(self):
        self.assertIsInstance(verbs.lookup("ghw", ["issue", "close"]), verbs.Verb)
        group = verbs.lookup("ghw", ["issue", "edit"])
        self.assertIsInstance(group, verbs.Group)
        self.assertEqual(group.name, "issue edit")
        self.assertEqual(group.children, ("title", "body", "kind", "priority"))
        self.assertEqual(verbs.lookup("ghw", []).name, "")

    def test_help_finds_a_verb_the_wrapper_omits(self):
        row = verbs.lookup("bdw", ["issue", "comment", "edit"])
        self.assertEqual(row.name, "issue comment edit")
        self.assertIsNotNone(verbs.omission("bdw", row))

    def test_a_word_help_does_not_know_gets_the_invocations_message(self):
        for words in (["issue", "clos"], ["issue", "label", "zzz"]):
            with self.subTest(words=words):
                with self.assertRaises(verbs.UsageError) as from_help:
                    verbs.lookup("ghw", words)
                with self.assertRaises(verbs.UsageError) as from_call:
                    verbs.walk("ghw", words)
                self.assertEqual(str(from_help.exception),
                                 str(from_call.exception))

    def test_a_word_beneath_a_verb_names_nothing(self):
        with self.assertRaises(verbs.UsageError) as refused:
            verbs.lookup("ghw", ["issue", "close", "now"])
        self.assertEqual(refused.exception.message,
                         "`ghw issue close` has no word 'now'")
        self.assertEqual(refused.exception.help, "ghw help issue close")


def _implementable(wrapper: str) -> set:
    return {row.name for row in verbs.VERBS
            if verbs.omission(wrapper, row) is None}


class CoverageProblemsTest(unittest.TestCase):
    def test_every_row_implemented_or_omitted_is_no_problem(self):
        for wrapper in verbs.WRAPPERS:
            with self.subTest(wrapper=wrapper):
                self.assertEqual(
                    verbs.coverage_problems(wrapper, _implementable(wrapper)),
                    [])

    def test_a_row_neither_implemented_nor_omitted_is_a_problem(self):
        handled = _implementable("ghw") - {"issue merge", "tracker prune"}
        self.assertEqual(verbs.coverage_problems("ghw", handled), [
            "ghw neither implements `issue merge` nor omits it with a reason",
            "ghw neither implements `tracker prune` nor omits it with a reason",
        ])

    def test_nothing_implemented_is_a_problem_per_row(self):
        self.assertEqual(len(verbs.coverage_problems("bdw", [])),
                         len(_implementable("bdw")))

    def test_a_row_not_built_yet_is_covered_by_the_issue_that_builds_it(self):
        handled = _implementable("ghw") - {"issue merge"}
        self.assertEqual(
            verbs.coverage_problems(
                "ghw", handled, {"issue merge": "agent-tooling-xyz"}),
            [])
        self.assertEqual(
            verbs.coverage_problems("ghw", handled, {"issue merge": " "}),
            ["ghw lists `issue merge` as not built without the Issue that "
             "builds it"])

    def test_a_row_cannot_be_both_implemented_and_not_built(self):
        self.assertEqual(
            verbs.coverage_problems(
                "ghw", _implementable("ghw"), {"issue merge": "x-1"}),
            ["ghw both implements `issue merge` and lists it as not built"])

    def test_a_wrapper_cannot_claim_a_verb_the_table_says_it_omits(self):
        problems = verbs.coverage_problems(
            "bdw", _implementable("bdw") | {"issue comment edit"},
            {"issue comment delete": "x-1"})
        self.assertEqual(len(problems), 2)
        for problem in problems:
            self.assertIn("which the table says it omits: Beads comments "
                          "are add-only", problem)

    def test_a_verb_of_the_wrappers_own_is_a_problem(self):
        # There is no platform-only Verb.
        self.assertEqual(
            verbs.coverage_problems(
                "bdw", _implementable("bdw") | {"issue sync"}),
            ["bdw names a Verb the table does not hold: `issue sync`"])


class EveryWrapperCoversTheTableTest(unittest.TestCase):
    """Every Wrapper implements each row or omits it with a reason.

    A Wrapper joins when it names its handlers module in verbs.WRAPPERS;
    until then there is nothing of it to hold to the table."""

    def _check(self, wrapper: str) -> None:
        found = verbs.declared(wrapper)
        if found is None:
            self.skipTest(f"{wrapper} is not built on the Verb grammar yet")
        handlers, unbuilt = found
        self.assertEqual(verbs.coverage_problems(wrapper, handlers, unbuilt), [])

    def test_bdw(self):
        self._check("bdw")

    def test_ghw(self):
        self._check("ghw")

    def test_fjw(self):
        self._check("fjw")

    def test_every_wrapper_has_its_test(self):
        self.assertEqual(
            {name[len("test_"):] for name in dir(self)
             if name.startswith("test_") and name != "test_every_wrapper_has_its_test"},
            set(verbs.WRAPPERS))


class DeclaredTest(unittest.TestCase):
    """How a Wrapper built on the grammar is found and held to the table."""

    def _built(self, **attributes):
        module = types.ModuleType("lib.fake_wrapper_verbs")
        for name, value in attributes.items():
            setattr(module, name, value)
        wrappers = dict(verbs.WRAPPERS)
        wrappers["ghw"] = verbs.Wrapper(
            "ghw", "GitHub", ("repo", "identity"),
            handlers="lib.fake_wrapper_verbs")
        return (mock.patch.dict(sys.modules, {module.__name__: module}),
                mock.patch.object(verbs, "WRAPPERS", wrappers))

    def test_a_wrapper_not_built_on_the_grammar_declares_nothing(self):
        wrappers = {name: verbs.Wrapper(name, "x", ()) for name in verbs.WRAPPERS}
        with mock.patch.object(verbs, "WRAPPERS", wrappers):
            self.assertIsNone(verbs.declared("ghw"))

    def test_handlers_and_unbuilt_come_from_the_module_the_table_names(self):
        handlers = {name: object() for name in _implementable("ghw")}
        del handlers["issue merge"]
        modules, wrappers = self._built(
            HANDLERS=handlers, UNBUILT={"issue merge": "agent-tooling-xyz"})
        with modules, wrappers:
            found_handlers, unbuilt = verbs.declared("ghw")
            self.assertIs(found_handlers, handlers)
            self.assertEqual(
                verbs.coverage_problems("ghw", found_handlers, unbuilt), [])

    def test_unbuilt_is_optional(self):
        modules, wrappers = self._built(HANDLERS={})
        with modules, wrappers:
            self.assertEqual(verbs.declared("ghw"), ({}, {}))

    def test_a_module_with_no_handlers_fails_loudly(self):
        modules, wrappers = self._built()
        with modules, wrappers:
            with self.assertRaises(AttributeError):
                verbs.declared("ghw")


if __name__ == "__main__":
    unittest.main()
