"""Unit tests for lib.verbs (the shared Verb table).

Three things are held here: the table to the proposal that agrees each
row, the table to the grammar's own rules, and every Wrapper to the
table.

Run from the cli/ directory:
    python3 -m unittest discover -s . -p '*_test.py'
"""

from __future__ import annotations

import dataclasses
import modulefinder
import re
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

if __package__ in (None, ""):  # direct invocation: python3 lib/verbs_test.py
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib import verbs

CLI = Path(__file__).resolve().parents[1]
PROPOSAL = CLI.parent / "docs" / "projects" / "verb-grammar" / "proposal.md"

# A row of one of the proposal's Verb tables: | `name` | `usage` | act |
_VERB_ROW = re.compile(r"^\| `([^`]+)` \| `([^`]+)` \| ([^|]+?) \|$")
# A row of its Compound Verbs table: | `name` | steps |
_COMPOUND_ROW = re.compile(r"^\| `([^`]+)` \| ([^|`]+?) \|$")
_BACKTICKED = re.compile(r"`([^`]+)`")
# A flag as the proposal writes one: `--name=` or `--name=value`.
_FLAG = re.compile(r"`--([a-z-]+)=([^`]*)`")
_REPEATABLE_FLAG = re.compile(r"`--([a-z-]+)=[^`]*` \(repeatable")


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
        match = _VERB_ROW.match(line)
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


# The name a list item under "The Verbs" opens with, bold or not.
_ITEM_OPENING = re.compile(r"^\*{0,2}`([a-z -]+)`")
# The one item that writes flags and opens with no Verb's name: it says
# what `issue list --ready=yes` means.
_ITEMS_OF = {"**Ready work**": "issue list"}


def _proposal_flag_items() -> dict:
    """Every list item under "The Verbs" that writes a flag, on one line,
    by the Verb it is about: name -> [item, ...]."""
    items = {}
    for item in _proposal_section("## The Verbs").split("\n- ")[1:]:
        item = " ".join(item.split("\n\n")[0].split())
        if not _FLAG.search(item):
            continue
        opening = _ITEM_OPENING.match(item)
        name = next((verb for start, verb in _ITEMS_OF.items()
                     if item.startswith(start)),
                    opening.group(1) if opening else None)
        items.setdefault(name, []).append(item)
    return items


def _platform_rows() -> dict:
    """The proposal's "What differs by platform" table: the first cell of
    each row -> its cell for each Wrapper."""
    rows = {}
    for line in _proposal_section("### What differs by platform").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split(" | ")]
        if len(cells) == 4 and not set(cells[1]) <= set("-"):
            rows[cells[0]] = dict(zip(("bdw", "ghw", "fjw"), cells[1:]))
    del rows["Verb"]
    return rows


def _verbs_named(label: str) -> set:
    """The default Verbs a first cell of that table names: '`issue parent`
    Verbs' is every Verb beneath the Verb Group, and '`issue comment
    edit`, `delete`' is `issue comment edit` and `issue comment delete`."""
    names = _BACKTICKED.findall(label)
    if label.endswith("Verbs"):
        return {row.name for row in verbs.VERBS
                if not row.is_twin and row.name.startswith(names[0] + " ")}
    first = names[0].split()
    return {names[0], *(" ".join([*first[:-1], name]) for name in names[1:])}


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

    def test_every_flag_the_proposal_writes_is_in_the_table_and_no_other(self):
        written = {name for name, _ in
                   _FLAG.findall(_proposal_section("## The Verbs"))}
        self.assertEqual(
            written,
            {flag.name for row in verbs.VERBS for flag in row.flags})

    def test_each_verbs_flags_are_the_ones_the_proposal_gives_it(self):
        # A flag is its Verb's by the list item it is written in, so one
        # added to any Verb's item is seen, a name another Verb already
        # uses included.
        items = _proposal_flag_items()
        self.assertEqual(
            set(items), {"issue show", "issue list", "issue create"},
            "a flag is written in an item that opens with no such Verb")
        section = _proposal_section("## The Verbs")
        self.assertEqual(
            len(_FLAG.findall(section)),
            sum(len(_FLAG.findall(item))
                for found in items.values() for item in found),
            "a flag is written outside any Verb's list item")
        for row in verbs.VERBS:
            if row.is_twin or row.name == "issue parent create":
                continue  # each takes another Verb's flags, pinned apart
            text = " ".join(items.get(row.name, ()))
            with self.subTest(verb=row.name):
                self.assertEqual(
                    {flag for flag, _ in _FLAG.findall(text)},
                    {flag.name for flag in row.flags})
                self.assertEqual(
                    set(_REPEATABLE_FLAG.findall(text)),
                    {flag.name for flag in row.flags if flag.repeatable})

    def test_a_flags_value_is_written_as_the_proposal_writes_it(self):
        written = {}
        for name, value in _FLAG.findall(_proposal_section("## The Verbs")):
            if value:
                written.setdefault(name, set()).add(value)
        self.assertEqual(
            sorted(written),
            ["claimed", "closed", "comments", "human-input", "ready"])
        for row in verbs.VERBS:
            for flag in row.flags:
                if flag.name in written:
                    with self.subTest(verb=row.name, flag=flag.name):
                        self.assertEqual({flag.value}, written[flag.name])
                else:
                    self.assertEqual(flag.choices, ())

    def test_issue_parent_create_takes_the_flags_issue_create_takes(self):
        self.assertEqual(verbs.verb("issue parent create").flags,
                         verbs.verb("issue create").flags)

    def test_the_compound_verbs_and_their_steps_are_the_proposals(self):
        expected = {}
        for line in _proposal_section("## Compound Verbs").splitlines():
            match = _COMPOUND_ROW.match(line)
            if match:
                expected[match.group(1)] = tuple(match.group(2).split("; "))
        self.assertEqual(len(expected), 5, "the proposal's table moved")
        self.assertEqual(
            {row.name: row.steps for row in verbs.VERBS
             if row.compound and not row.is_twin},
            expected)
        for row in verbs.VERBS:
            self.assertEqual(row.compound, bool(row.steps))

    def test_the_omissions_are_the_ones_the_proposal_agrees(self):
        expected = {wrapper: {} for wrapper in verbs.WRAPPERS}
        for label, cells in _platform_rows().items():
            for wrapper, cell in cells.items():
                if cell.startswith("omitted:"):
                    for name in _verbs_named(label):
                        expected[wrapper][name] = cell[len("omitted:"):].strip()
        self.assertEqual(
            {wrapper: set(names) for wrapper, names in expected.items()},
            {"bdw": {"issue comment edit", "issue comment delete"},
             "ghw": set(),
             "fjw": {"issue parent set", "issue parent clear",
                     "issue parent create"}},
            "the proposal's omissions moved")
        for wrapper, names in expected.items():
            omitted = {row.name: verbs.omission(wrapper, row)
                       for row in verbs.VERBS
                       if not row.is_twin and verbs.omission(wrapper, row)}
            with self.subTest(wrapper=wrapper):
                self.assertEqual(set(omitted), set(names))
                for name, reason in names.items():
                    # The reason a caller is given says what the proposal
                    # says, with the platform named.
                    self.assertIn(reason, omitted[name])

    def test_the_proposal_agrees_no_omitted_flag(self):
        self.assertEqual(verbs._OMITTED_FLAGS, {})

    def test_the_link_types_are_the_proposals(self):
        cells = _platform_rows()["`issue link` types"]
        written = {wrapper: set(_BACKTICKED.findall(cell))
                   for wrapper, cell in cells.items()}
        self.assertEqual(written, {
            "bdw": {"blocked-by", "relates-to", "discovered-from"},
            "ghw": {"blocked-by", "relates-to"},
            "fjw": {"blocked-by"},
        }, "the proposal's link types moved")
        # ghw's `relates-to` waits on GitHub's own link of that name being
        # confirmed, so the table does not hold it yet. When the proposal
        # drops the condition, the table gains the type.
        self.assertIn("`relates-to` once", cells["ghw"])
        written["ghw"].discard("relates-to")
        self.assertEqual(
            {wrapper: set(found) for wrapper, found in verbs.LINK_TYPES.items()},
            written)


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
                    self.assertFalse(row.compound)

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

    def test_a_closed_flag_lists_its_choices(self):
        choices = {flag.name: flag.choices
                   for flag in verbs.verb("issue list").flags if flag.choices}
        self.assertEqual(choices, {
            "claimed": ("yes", "no", "mine"),
            "human-input": ("yes", "no"),
            "closed": ("only", "include"),
            "ready": ("yes",),
        })

    def test_a_link_type_two_wrappers_share_has_one_name_and_one_blocks(self):
        self.assertEqual(set(verbs.LINK_TYPES), set(verbs.WRAPPERS))
        for wrapper, link_types in verbs.LINK_TYPES.items():
            with self.subTest(wrapper=wrapper):
                self.assertEqual(link_types[0], verbs.BLOCKED_BY)
                self.assertEqual(len(link_types), len(set(link_types)))
        self.assertEqual(verbs.BLOCKING_LINK_TYPES, {"blocked-by"})
        self.assertEqual(verbs.verb("issue link add").kind_of_act,
                         "add; change for a blocking type")


class TwinsTest(unittest.TestCase):
    def test_a_twin_is_its_default_verb_under_issue_any(self):
        # Pinned although twins are generated: a twin written out by hand
        # one day must still differ from its default Verb in nothing.
        for row in verbs.VERBS:
            if not row.is_twin:
                continue
            default = verbs.verb(row.default)
            with self.subTest(twin=row.name):
                self.assertEqual(
                    row.words, ("issue", "any", *default.words[1:]))
                self.assertEqual(row.slots, default.slots)
                self.assertEqual(row.flags, default.flags)
                self.assertEqual(row.steps, default.steps)
                self.assertEqual(row.kind_of_act, default.kind_of_act)
                self.assertTrue(default.has_twin)
                self.assertFalse(row.has_twin)

    def test_no_check_and_no_twin(self):
        # The reads, `issue create`, `issue comment add`, and `issue claim`.
        unchecked = {row.name for row in verbs.VERBS
                     if row.words[0] == "issue" and not row.is_twin
                     and not row.checks_ownership}
        self.assertEqual(unchecked, {
            "issue show", "issue list", "issue search", "issue create",
            "issue comment add", "issue claim",
        })
        for row in verbs.VERBS:
            if row.words[0] != "issue":
                self.assertFalse(row.checks_ownership, row.name)

    def test_who_refuses_the_fallback_actor_id(self):
        # Each Verb that makes the check, and `issue claim`; never a read,
        # `issue create`, `issue comment add`, or an `issue any` Verb.
        refusing = {row.name for row in verbs.VERBS
                    if row.refuses_fallback_actor}
        self.assertEqual(len(refusing), 24)
        self.assertIn("issue claim", refusing)
        self.assertIn("issue close", refusing)
        for name in ("issue show", "issue create", "issue comment add",
                     "issue any close", "orient", "tracker apply"):
            self.assertNotIn(name, refusing)


class WrappersTest(unittest.TestCase):
    def test_the_three_wrappers(self):
        self.assertEqual(list(verbs.WRAPPERS), ["bdw", "ghw", "fjw"])
        for name, wrapper in verbs.WRAPPERS.items():
            self.assertEqual(wrapper.name, name)

    def test_each_wrapper_names_a_skill_this_repo_ships(self):
        self.assertEqual(verbs.WRAPPERS["bdw"].skill_line,
                         "Agents, load /use-bd immediately.")
        for wrapper in verbs.WRAPPERS.values():
            with self.subTest(wrapper=wrapper.name):
                self.assertTrue(
                    (CLI.parent / "skills" / wrapper.skill / "SKILL.md")
                    .is_file())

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
        with mock.patch.dict(verbs._OMITTED_FLAGS,
                             {"fjw": {"parent": "no such thing here"}}):
            self.assertEqual(
                verbs.verb("issue create").usage("fjw"),
                "fjw issue create <repo> <identity> <kind> <priority> "
                "<state> <issue-file> [--label=<label>]... "
                "[--blocked-by=<issue>]...",
            )
            self.assertEqual(verbs.flag_omission("fjw", "parent"),
                             "no such thing here")
            self.assertIsNone(verbs.flag_omission("fjw", "label"))
            self.assertIsNone(verbs.flag_omission("ghw", "parent"))
            self.assertIn("[--parent=<issue>]",
                          verbs.verb("issue create").usage("ghw"))

    def test_a_verbs_own_refusal_has_the_shape_of_the_parsers(self):
        error = verbs.usage_error(
            "ghw", verbs.verb("issue close"), "no Close Reason has the token 'x'")
        self.assertEqual(
            str(error),
            "error: no Close Reason has the token 'x'\n"
            "usage: ghw issue close <repo> <identity> <close-reason> <issue> "
            "<reason-file>\n"
            "help: ghw help issue close",
        )


class OmissionsTest(unittest.TestCase):
    def test_a_twin_is_omitted_with_its_default_verb(self):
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

    def test_every_omission_names_a_default_row_and_a_wrapper_with_a_reason(self):
        for wrapper, entries in verbs._OMITTED_VERBS.items():
            self.assertIn(wrapper, verbs.WRAPPERS)
            for names, reason in entries:
                self.assertTrue(reason.strip())
                for name in names:
                    with self.subTest(wrapper=wrapper, verb=name):
                        self.assertFalse(verbs.verb(name).is_twin)

    def test_a_verb_group_is_omitted_when_every_verb_beneath_it_is(self):
        for wrapper, words, reason in (
            ("fjw", ["issue", "parent"], "Forgejo has no sub-issues"),
            ("fjw", ["issue", "any", "parent"], "Forgejo has no sub-issues"),
            ("bdw", ["issue", "any", "comment"], "Beads comments are add-only"),
            # `issue comment add` is there on bdw, so the group is.
            ("bdw", ["issue", "comment"], None),
            ("ghw", ["issue", "parent"], None),
            ("fjw", ["issue"], None),
            ("fjw", [], None),
        ):
            with self.subTest(wrapper=wrapper, words=words):
                self.assertEqual(
                    verbs.omission(wrapper, verbs.lookup(wrapper, words)),
                    reason)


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

    def test_a_word_is_quoted_so_it_cannot_forge_a_line(self):
        with self.assertRaises(verbs.UsageError) as refused:
            verbs.walk("ghw", ["issue", "x\nerror: forged"])
        self.assertEqual(len(str(refused.exception).splitlines()), 2)

    def test_a_verb_the_platform_omits_is_refused_with_the_reason(self):
        for wrapper, argv, name in (
            ("bdw", ["issue", "comment", "edit", "x-1", "c1", "f"],
             "issue comment edit"),
            ("bdw", ["issue", "any", "comment", "delete", "x-1", "c1"],
             "issue any comment delete"),
            ("fjw", ["issue", "parent", "set", "r", "i", "1", "2"],
             "issue parent set"),
            ("fjw", ["issue", "any", "parent", "create"],
             "issue any parent create"),
        ):
            with self.subTest(wrapper=wrapper, argv=argv):
                with self.assertRaises(verbs.UsageError) as refused:
                    verbs.walk(wrapper, argv)
                self.assertEqual(
                    refused.exception.message,
                    f"{wrapper} has no `{name}`: "
                    f"{verbs.omission(wrapper, verbs.verb(name))}")
                self.assertEqual(refused.exception.help,
                                 f"{wrapper} help {name}")
        # The same words run on a platform that can do them.
        row, _ = verbs.walk("ghw", ["issue", "comment", "edit"])
        self.assertEqual(row.name, "issue comment edit")

    def test_a_verb_group_the_platform_omits_is_refused_with_the_reason(self):
        for argv in (["issue", "parent"], ["issue", "any", "parent"]):
            with self.subTest(argv=argv):
                with self.assertRaises(verbs.UsageError) as refused:
                    verbs.walk("fjw", argv)
                group = " ".join(argv)
                self.assertEqual(
                    refused.exception.message,
                    f"fjw has no `{group}` Verbs: Forgejo has no sub-issues")
                self.assertEqual(refused.exception.help, f"fjw help {group}")
        with self.assertRaises(verbs.UsageError) as refused:
            verbs.walk("ghw", ["issue", "parent"])
        self.assertIn("is a Verb Group, not a Verb", refused.exception.message)

    def test_a_word_beneath_an_omitted_group_is_still_just_a_word(self):
        # The group's reason would mislead: bdw's comments are add-only,
        # and this caller was adding. A mistyped word gets the close one,
        # and running that gives the reason.
        with self.assertRaises(verbs.UsageError) as refused:
            verbs.walk("bdw", ["issue", "any", "comment", "add", "x-1", "f"])
        self.assertEqual(refused.exception.message,
                         "`bdw issue any comment` has no word 'add'")
        with self.assertRaises(verbs.UsageError) as refused:
            verbs.walk("fjw", ["issue", "parent", "sett", "1"])
        self.assertEqual(
            refused.exception.message,
            "`fjw issue parent` has no word 'sett'; close to it: set")

    def test_the_text_a_wrapper_prints(self):
        with self.assertRaises(verbs.UsageError) as refused:
            verbs.walk("ghw", ["issue"])
        self.assertEqual(
            str(refused.exception),
            "error: `ghw issue` is a Verb Group, not a Verb: it runs "
            "nothing\nhelp: ghw help issue",
        )

    def test_a_callers_own_mistake_is_not_a_usage_error(self):
        for call in (verbs.walk, verbs.lookup):
            with self.subTest(call=call.__name__):
                with self.assertRaises(KeyError):
                    call("xyz", ["issue", "close"])
                with self.assertRaises(TypeError):
                    call("ghw", "issue close")


class LookupTest(unittest.TestCase):
    def test_words_name_a_verb_or_a_verb_group(self):
        self.assertIsInstance(verbs.lookup("ghw", ["issue", "close"]), verbs.Verb)
        group = verbs.lookup("ghw", ["issue", "edit"])
        self.assertIsInstance(group, verbs.Group)
        self.assertEqual(group.name, "issue edit")
        self.assertEqual(group.children, ("title", "body", "kind", "priority"))
        self.assertEqual(verbs.lookup("ghw", []).name, "")

    def test_help_finds_what_the_wrapper_omits(self):
        row = verbs.lookup("bdw", ["issue", "comment", "edit"])
        self.assertEqual(row.name, "issue comment edit")
        self.assertIsNotNone(verbs.omission("bdw", row))
        group = verbs.lookup("fjw", ["issue", "parent"])
        self.assertEqual(group.children, ("set", "clear", "create"))

    def test_a_word_help_does_not_know_gets_the_invocations_message(self):
        for wrapper, words in (
            ("ghw", ["issue", "clos"]),
            ("ghw", ["issue", "label", "zzz"]),
            # Beneath a Verb Group the Wrapper omits, too.
            ("fjw", ["issue", "parent", "sett"]),
            ("bdw", ["issue", "any", "comment", "edti"]),
        ):
            with self.subTest(wrapper=wrapper, words=words):
                with self.assertRaises(verbs.UsageError) as from_help:
                    verbs.lookup(wrapper, words)
                with self.assertRaises(verbs.UsageError) as from_call:
                    verbs.walk(wrapper, words)
                self.assertEqual(str(from_help.exception),
                                 str(from_call.exception))

    def test_a_word_beneath_a_verb_names_nothing(self):
        with self.assertRaises(verbs.UsageError) as refused:
            verbs.lookup("ghw", ["issue", "close", "now"])
        self.assertEqual(refused.exception.message,
                         "`ghw issue close` has no word 'now'")
        self.assertEqual(refused.exception.help, "ghw help issue close")


def _run():
    """A stand-in for what a Wrapper runs for a Verb."""


def _implementable(wrapper: str) -> dict:
    return {row.name: _run for row in verbs.VERBS
            if verbs.omission(wrapper, row) is None}


def _without(handlers: dict, *names: str) -> dict:
    return {name: handler for name, handler in handlers.items()
            if name not in names}


class CoverageProblemsTest(unittest.TestCase):
    def test_every_row_implemented_or_omitted_is_no_problem(self):
        for wrapper in verbs.WRAPPERS:
            with self.subTest(wrapper=wrapper):
                self.assertEqual(
                    verbs.coverage_problems(wrapper, _implementable(wrapper)),
                    [])

    def test_names_alone_implement_nothing(self):
        # A list, a set, or a dict's keys would say a Verb is implemented
        # and show nothing that implements it.
        handlers = _implementable("ghw")
        for names in (list(handlers), set(handlers), handlers.keys()):
            with self.subTest(names=type(names).__name__):
                with self.assertRaises(TypeError):
                    verbs.coverage_problems("ghw", names)

    def test_a_row_neither_implemented_nor_omitted_is_a_problem(self):
        handled = _without(_implementable("ghw"), "issue merge", "tracker prune")
        self.assertEqual(verbs.coverage_problems("ghw", handled), [
            "ghw neither implements `issue merge` nor omits it with a reason",
            "ghw neither implements `tracker prune` nor omits it with a reason",
        ])

    def test_nothing_implemented_is_a_problem_per_row(self):
        self.assertEqual(len(verbs.coverage_problems("bdw", {})),
                         len(_implementable("bdw")))

    def test_a_handler_that_cannot_be_called_implements_nothing(self):
        handled = {**_implementable("ghw"), "issue merge": None,
                   "issue close": "lib.github.close"}
        self.assertEqual(verbs.coverage_problems("ghw", handled), [
            "ghw implements `issue close` with something that cannot be called",
            "ghw implements `issue merge` with something that cannot be called",
        ])

    def test_a_row_not_built_yet_is_covered_by_the_issue_that_builds_it(self):
        handled = _without(_implementable("ghw"), "issue merge")
        self.assertEqual(
            verbs.coverage_problems(
                "ghw", handled, {"issue merge": "agent-tooling-xyz"}),
            [])
        for issue in (" ", "", None, 42):
            with self.subTest(issue=issue):
                self.assertEqual(
                    verbs.coverage_problems(
                        "ghw", handled, {"issue merge": issue}),
                    ["ghw lists `issue merge` as not built without the "
                     "Issue that builds it"])

    def test_a_row_cannot_be_both_implemented_and_not_built(self):
        self.assertEqual(
            verbs.coverage_problems(
                "ghw", _implementable("ghw"), {"issue merge": "x-1"}),
            ["ghw both implements `issue merge` and lists it as not built"])

    def test_a_wrapper_cannot_claim_a_verb_the_table_says_it_omits(self):
        problems = verbs.coverage_problems(
            "bdw", {**_implementable("bdw"), "issue comment edit": _run},
            {"issue comment delete": "x-1"})
        self.assertEqual(len(problems), 2)
        for problem in problems:
            self.assertIn("which the table says it omits: Beads comments "
                          "are add-only", problem)

    def test_a_verb_of_the_wrappers_own_is_a_problem(self):
        # There is no platform-only Verb.
        self.assertEqual(
            verbs.coverage_problems(
                "bdw", {**_implementable("bdw"), "issue sync": _run}),
            ["bdw names a Verb the table does not hold: `issue sync`"])


def _imports_the_shared_table(script: Path, cli: Path = CLI) -> bool:
    """True when `script` imports lib.verbs or lib.verb_arguments, itself
    or through a module it imports. `cli` is where `lib` is found.

    An import of `lib` that cannot be followed is an error, not a "no":
    the trace would otherwise answer for code it never read."""
    finder = modulefinder.ModuleFinder(path=[str(cli), *sys.path])
    finder.run_script(str(script))
    # any_missing_maybe() tells a module that is missing from a name a
    # package defines (`from lib.package import CONSTANT`), which
    # badmodules alone lists as missing too. Three valid imports still
    # count as missing, and so fail here loudly: a name a package gets
    # through a relative `from .x import *`, one its module-level
    # `__getattr__` serves, and a package importing a name from itself.
    missing, _ = finder.any_missing_maybe()
    unread = sorted(name for name in missing
                    if name == "lib" or name.startswith("lib."))
    if unread:
        raise AssertionError(
            f"{script.name} imports what could not be followed: {unread}")
    return bool({"lib.verbs", "lib.verb_arguments"} & set(finder.modules))


class EveryWrapperCoversTheTableTest(unittest.TestCase):
    """Every Wrapper implements each row or omits it with a reason.

    A Wrapper joins when it names its handlers module in verbs.WRAPPERS.
    Until then its command must not be built on the shared table at all,
    so that no Wrapper runs the grammar's Verbs and escapes this test."""

    def _check(self, wrapper: str) -> None:
        found = verbs.declared(wrapper)
        if found is None:
            command = CLI / wrapper
            if command.exists():
                self.assertFalse(
                    _imports_the_shared_table(command),
                    f"{wrapper} is built on the shared Verb table and names "
                    f"no handlers module in verbs.WRAPPERS")
            self.skipTest(f"{wrapper} is not built on the Verb grammar yet")
        self.assertEqual(
            verbs.coverage_problems(wrapper, found.handlers, found.unbuilt), [])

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


class JoiningTest(unittest.TestCase):
    """How a Wrapper built on the grammar is found and held to the table."""

    def _built(self, **attributes):
        module = types.ModuleType("lib.fake_wrapper_verbs")
        for name, value in attributes.items():
            setattr(module, name, value)
        wrappers = dict(verbs.WRAPPERS)
        wrappers["ghw"] = dataclasses.replace(
            wrappers["ghw"], handlers="lib.fake_wrapper_verbs")
        return (mock.patch.dict(sys.modules, {module.__name__: module}),
                mock.patch.object(verbs, "WRAPPERS", wrappers))

    def test_no_wrapper_has_joined_yet(self):
        # Delete this with the first change that puts a Wrapper on the
        # grammar; it is here so that the skips above are no surprise.
        for wrapper in verbs.WRAPPERS:
            self.assertIsNone(verbs.declared(wrapper))

    def test_handlers_and_unbuilt_come_from_the_module_the_table_names(self):
        handlers = _without(_implementable("ghw"), "issue merge")
        modules, wrappers = self._built(
            HANDLERS=handlers, UNBUILT={"issue merge": "agent-tooling-xyz"})
        with modules, wrappers:
            found = verbs.declared("ghw")
            self.assertIs(found.handlers, handlers)
            self.assertEqual(
                verbs.coverage_problems("ghw", found.handlers, found.unbuilt),
                [])

    def test_unbuilt_and_help_are_optional(self):
        modules, wrappers = self._built(HANDLERS={})
        with modules, wrappers:
            self.assertEqual(verbs.declared("ghw"),
                             verbs.Declared({}, {}, {}))

    def test_a_module_with_no_handlers_fails_loudly(self):
        modules, wrappers = self._built()
        with modules, wrappers:
            with self.assertRaises(AttributeError):
                verbs.declared("ghw")

    def test_a_command_built_on_the_table_is_seen_through_what_it_imports(self):
        with tempfile.TemporaryDirectory() as scratch:
            scratch = Path(scratch)
            (scratch / "lib").mkdir()
            for name, source in (
                ("__init__.py", ""),
                ("verbs.py", ""),
                ("verb_arguments.py", ""),
                ("platform_verbs.py", "from lib import verb_arguments\n"),
            ):
                (scratch / "lib" / name).write_text(source, encoding="utf-8")
            (scratch / "lib" / "package").mkdir()
            (scratch / "lib" / "package" / "__init__.py").write_text(
                "CONSTANT = 1\n", encoding="utf-8")
            for name, source, expected in (
                ("direct", "from lib import verbs\n", True),
                ("from_it", "from lib.verbs import walk\n", True),
                ("indirect", "from lib import platform_verbs\n", True),
                ("in_a_function",
                 "def main():\n    import lib.verb_arguments\n", True),
                ("neither", "import json\n", False),
                # A name a package defines is followed, not lost.
                ("a_packages_name", "from lib.package import CONSTANT\n",
                 False),
            ):
                script = scratch / name
                script.write_text(source, encoding="utf-8")
                with self.subTest(script=name):
                    self.assertEqual(
                        _imports_the_shared_table(script, scratch), expected)
            lost = scratch / "lost"
            lost.write_text("from lib import no_such_module\n",
                            encoding="utf-8")
            with self.assertRaises(AssertionError):
                _imports_the_shared_table(lost, scratch)

    def test_bdws_command_is_read_and_is_not_built_on_the_table(self):
        # Today it passes its arguments through to bd. That the trace
        # really followed its imports is the helper's own check.
        self.assertFalse(_imports_the_shared_table(CLI / "bdw"))

    def test_handlers_that_are_not_a_mapping_fail_loudly(self):
        modules, wrappers = self._built(HANDLERS=list(_implementable("ghw")))
        with modules, wrappers:
            found = verbs.declared("ghw")
            with self.assertRaises(TypeError):
                verbs.coverage_problems("ghw", found.handlers, found.unbuilt)


if __name__ == "__main__":
    unittest.main()
