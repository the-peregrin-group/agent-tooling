"""Unit tests for lib.verb_command and lib.verb_help.

What is held here: the same mistake prints the same text on every
Wrapper, and a help page has the same layout on every Wrapper. No Wrapper
has to be built on the grammar for that: each is given stand-in handlers.

Run from the cli/ directory:
    python3 -m unittest discover -s . -p '*_test.py'
"""

from __future__ import annotations

import contextlib
import dataclasses
import io
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

if __package__ in (None, ""):  # direct: python3 lib/verb_command_test.py
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib import plan, staging, tokens, verb_command, verb_help, verbs

_ISSUE = "agent-tooling-xyz"
_WHERE = {"bdw": [], "ghw": ["the-org/the-repo", "agent"],
          "fjw": ["the-org/the-repo", "agent"]}
_WHERE_USAGE = {"bdw": "", "ghw": "<repo> <identity> ",
                "fjw": "<repo> <identity> "}
_SKILL = {"bdw": "use-bd", "ghw": "use-github", "fjw": "use-forgejo"}


@contextlib.contextmanager
def _built(wrapper: str, handler=lambda call: None, unbuilt=(), help=None):
    """`wrapper` built on the grammar, with `handler` for every Verb its
    platform can do but the ones named in `unbuilt`."""
    module = types.ModuleType("lib.fake_wrapper_verbs")
    module.HANDLERS = {
        row.name: handler for row in verbs.VERBS
        if verbs.omission(wrapper, row) is None and row.name not in unbuilt}
    module.HANDLERS["help"] = verb_command.print_help
    module.UNBUILT = {name: _ISSUE for name in unbuilt}
    module.HELP = help or {}
    entry = dataclasses.replace(verbs.WRAPPERS[wrapper],
                                handlers=module.__name__)
    with mock.patch.dict(sys.modules, {module.__name__: module}), \
            mock.patch.dict(verbs.WRAPPERS, {wrapper: entry}):
        yield module


def _run(wrapper: str, *argv: str):
    """(exit code, stdout, stderr) of one invocation."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = verb_command.run(wrapper, list(argv))
    return code, out.getvalue(), err.getvalue()


class SameRefusalOnEveryWrapperTest(unittest.TestCase):
    """The same mistake prints the same text, but for the Wrapper's name,
    what `<where>` stands for there, and its skill."""

    def _assert_refused(self, argv, expected: str, unbuilt=()) -> None:
        for wrapper in verbs.WRAPPERS:
            with self.subTest(wrapper=wrapper, argv=argv), \
                    _built(wrapper, unbuilt=unbuilt):
                text = (expected + "Agents, load /{skill} immediately.\n")
                self.assertEqual(
                    _run(wrapper, *argv),
                    (2, "", text.replace("{w}", wrapper)
                     .replace("{where}", _WHERE_USAGE[wrapper])
                     .replace("{skill}", _SKILL[wrapper])))

    def test_a_mistyped_word(self):
        self._assert_refused(
            ["issue", "clos", "42"],
            "error: `{w} issue` has no word 'clos'; close to it: close\n")
        self._assert_refused(
            ["issue", "label", "zzz"],
            "error: `{w} issue label` has no word 'zzz'\n"
            "help: {w} help issue label\n")

    def test_a_mistyped_word_in_help_reads_the_same(self):
        self._assert_refused(
            ["help", "issue", "clos"],
            "error: `{w} issue` has no word 'clos'; close to it: close\n")

    def test_a_flag_before_the_verb(self):
        for argv, level in ((["--json", "issue", "list"], ""),
                            (["issue", "--json", "list"], " issue")):
            self._assert_refused(
                argv,
                "error: no flag comes before the Verb: '--json' is where a "
                "word of the Verb's name goes\n"
                "help: {w} help" + level + "\n")

    def test_a_verb_group_run_alone(self):
        self._assert_refused(
            ["issue", "edit"],
            "error: `{w} issue edit` is a Verb Group, not a Verb: it runs "
            "nothing\n"
            "help: {w} help issue edit\n")
        self._assert_refused(
            [], "error: `{w}` needs a Verb: it runs nothing\nhelp: {w} help\n")

    def test_help_as_a_flag_after_a_verb(self):
        self._assert_refused(
            ["issue", "close", "--help"],
            "error: help is a Verb of its own, never a flag\n"
            "usage: {w} issue close {where}<close-reason> <issue> "
            "<reason-file>\n"
            "help: {w} help issue close\n")

    def test_a_verb_not_built_yet_does_not_read_as_omitted(self):
        # Said before the arguments are read: no spelling of them would run.
        for arguments in ([], ["--bogus"]):
            self._assert_refused(
                ["issue", "close", *arguments],
                "error: `{w} issue close` is not built yet: Issue "
                "agent-tooling-xyz builds it\n"
                "help: {w} help issue close\n",
                unbuilt=("issue close",))

    def test_an_omitted_verb(self):
        # No Verb is omitted on all three, so one is, for this test.
        omitted = {wrapper: ((("issue delete",), "no such thing here"),)
                   for wrapper in verbs.WRAPPERS}
        with mock.patch.object(verbs, "_OMITTED_VERBS", omitted):
            for words in ("issue delete", "issue any delete"):
                self._assert_refused(
                    [*words.split(), "42"],
                    "error: {w} has no `" + words + "`: no such thing here\n"
                    "help: {w} help " + words + "\n")


class RunTest(unittest.TestCase):
    def test_a_handler_is_given_the_verb_and_its_arguments(self):
        for wrapper, where in _WHERE.items():
            calls = []
            with self.subTest(wrapper=wrapper), _built(wrapper, calls.append):
                self.assertEqual(
                    _run(wrapper, "issue", "any", "link", "add", *where,
                         "blocked-by", "1", "2"), (0, "", ""))
                self.assertEqual(_run(wrapper, "issue", "list", *where,
                                      "--state=a", "--state=b"), (0, "", ""))
            first, second = calls
            self.assertEqual(first.wrapper, wrapper)
            self.assertEqual(first.verb.name, "issue any link add")
            self.assertFalse(first.verb.checks_ownership)
            self.assertEqual(first.values["other-issue"], "2")
            self.assertEqual(second.flags, {"state": ("a", "b")})

    def test_a_handlers_own_refusal_has_the_same_shape(self):
        def refuse(call):
            raise call.usage_error("no Issue State has the token 'x'")
        with _built("bdw", refuse):
            self.assertEqual(
                _run("bdw", "issue", "claim", "x", "42"),
                (2, "",
                 "error: no Issue State has the token 'x'\n"
                 "usage: bdw issue claim <state> <issue>\n"
                 "help: bdw help issue claim\n"
                 "Agents, load /use-bd immediately.\n"))

    def test_every_ending_but_success_names_the_skill(self):
        def exits(code):
            def handler(call):
                print("why", file=sys.stderr)
                sys.exit(code)
            return handler
        for code in (1, 2, 3, 4, 5):
            for how, handler in (("returned", lambda call, code=code: code),
                                 ("exited", exits(code))):
                with self.subTest(code=code, how=how), _built("ghw", handler):
                    got, _, err = _run("ghw", "orient", *_WHERE["ghw"])
                    self.assertEqual(got, code)
                    self.assertTrue(err.endswith(
                        "Agents, load /use-github immediately.\n"))
        for handler in (lambda call: 0, lambda call: None, exits(0)):
            with _built("ghw", handler):
                code, _, err = _run("ghw", "orient", *_WHERE["ghw"])
                self.assertEqual(code, plan.EXIT_OK)
                self.assertNotIn("Agents", err)

    def test_what_shared_code_raises_is_the_same_refusal(self):
        for error in (tokens.TokenError("no such token"),
                      staging.StagingPathError("no such token")):
            def handler(call, error=error):
                raise error
            with self.subTest(error=type(error)), _built("bdw", handler):
                self.assertEqual(
                    _run("bdw", "issue", "claim", "x", "42"),
                    (2, "",
                     "error: no such token\n"
                     "usage: bdw issue claim <state> <issue>\n"
                     "help: bdw help issue claim\n"
                     "Agents, load /use-bd immediately.\n"))

    def test_an_exit_with_words_ends_with_the_skill_too(self):
        def handler(call):
            sys.exit("stopped")
        with _built("bdw", handler):
            self.assertEqual(
                _run("bdw", "orient"),
                (1, "", "stopped\nAgents, load /use-bd immediately.\n"))

    def test_a_crash_is_not_dressed_as_a_refusal(self):
        def crash(call):
            raise ValueError("a defect")
        with _built("ghw", crash), self.assertRaises(ValueError):
            _run("ghw", "orient", *_WHERE["ghw"])

    def test_a_wrapper_not_built_on_the_grammar_fails_loudly(self):
        entry = dataclasses.replace(verbs.WRAPPERS["ghw"], handlers=None)
        with mock.patch.dict(verbs.WRAPPERS, {"ghw": entry}), \
                self.assertRaises(RuntimeError):
            _run("ghw", "help")


class HelpPageTest(unittest.TestCase):
    def _page(self, wrapper: str, *words: str) -> str:
        code, out, err = _run(wrapper, "help", *words)
        self.assertEqual((code, err), (0, ""))
        return out

    def test_a_verbs_page_is_laid_out_the_same_on_every_wrapper(self):
        for wrapper in verbs.WRAPPERS:
            with self.subTest(wrapper=wrapper), \
                    _built(wrapper, help={"issue close": "What it does here."}):
                self.assertEqual(self._page(wrapper, "issue", "close"), f"""\
`{wrapper} issue close`: a Verb

usage: {wrapper} issue close {_WHERE_USAGE[wrapper]}<close-reason> <issue> <reason-file>

What it does here.

Kind of act:
  change

Ownership:
  Acts only where the caller holds the claim on <issue>, or filed it and nobody else has claimed it.
  Its twin, `{wrapper} issue any close`, makes no such check.
  Refuses a session that has only the fallback Actor ID.

Arguments:
  <close-reason>: a token, which is the name in lowercase, each run of characters other than ASCII letters, digits, `.`, `_`, `:`, and `/` turned into one hyphen, and no hyphen left at either end. `{wrapper} orient` lists the Tracker Schema's.
  <reason-file>: a path in a staging directory, /tmp/claude/ or ~/.claude/jobs/<job-id>/tmp/

Agents, load /{_SKILL[wrapper]} immediately.
""")

    def test_a_groups_page_is_laid_out_the_same_on_every_wrapper(self):
        for wrapper in verbs.WRAPPERS:
            where = _WHERE_USAGE[wrapper]
            with self.subTest(wrapper=wrapper), \
                    _built(wrapper, unbuilt=("issue edit kind",
                                             "issue edit priority"),
                           help={"issue edit": "One Verb per field."}):
                self.assertEqual(self._page(wrapper, "issue", "edit"), f"""\
`{wrapper} issue edit`: a Verb Group, which runs nothing itself

One Verb per field.

Verbs:
  {wrapper} issue edit title {where}<issue> <title-file>
  {wrapper} issue edit body {where}<issue> <body-file>

Twins, which make no check of whose Issue or comment it is:
  {wrapper} help issue any edit

Not built yet:
  Issue agent-tooling-xyz builds: `issue edit kind`, `issue edit priority`

For one Verb or Verb Group: `{wrapper} help issue edit <word>...`

Agents, load /{_SKILL[wrapper]} immediately.
""")

    def test_the_wrappers_page(self):
        for wrapper in verbs.WRAPPERS:
            with self.subTest(wrapper=wrapper), \
                    _built(wrapper, help={"": "What this Wrapper is."}):
                page = self._page(wrapper)
                self.assertTrue(page.startswith(
                    f"`{wrapper}`: a Wrapper, whose Verbs are below\n\n"
                    f"What this Wrapper is.\n\nVerbs:\n"
                    f"  {wrapper} help [<word>...]\n"))
                self.assertIn(f"\n  {wrapper} help issue any\n", page)
                self.assertNotIn(f"  {wrapper} issue any ", page)
                self.assertIn(f"`{wrapper} help <word>...`", page)

    def test_every_verb_is_listed_in_help(self):
        unbuilt = ("issue merge", "issue any merge")
        for wrapper in verbs.WRAPPERS:
            with _built(wrapper, unbuilt=unbuilt):
                root = self._page(wrapper)
                twins = self._page(wrapper, "issue", "any")
                for row in verbs.VERBS:
                    with self.subTest(wrapper=wrapper, verb=row.name):
                        page = twins if row.is_twin else root
                        if row.name in unbuilt:
                            self.assertIn(f"`{row.name}`", page)
                        elif verbs.omission(wrapper, row) is None:
                            self.assertIn(f"  {row.usage(wrapper)}\n", page)
                        else:
                            self.assertNotIn(row.usage(wrapper), page)

    def test_what_a_wrapper_omits_has_a_section_and_a_group_is_listed_once(self):
        with _built("fjw"):
            section = ("What fjw omits:\n"
                       "  `issue any parent` (set, clear, create): Forgejo "
                       "has no sub-issues\n")
            self.assertIn(section, self._page("fjw", "issue", "any"))
            self.assertIn(
                "  `issue parent` (set, clear, create): Forgejo has no "
                "sub-issues\n", self._page("fjw"))
        with _built("bdw"):
            page = self._page("bdw", "issue")
            for line in (
                "`issue comment edit`: Beads comments are add-only",
                "`issue comment delete`: Beads comments are add-only",
                "`issue any comment` (edit, delete): Beads comments are "
                "add-only",
            ):
                self.assertEqual(page.count(f"  {line}\n"), 1)
            # Its twins are omitted too, so there is no page to point to.
            self.assertNotIn("Twins", self._page("bdw", "issue", "comment"))
        with _built("ghw"):
            self.assertNotIn("omits", self._page("ghw"))

    def test_the_page_of_what_a_wrapper_omits_gives_the_reason(self):
        with _built("bdw", help={"issue comment edit": "Add a correction."}):
            for words in (("issue", "comment", "edit"),
                          ("issue", "any", "comment", "edit")):
                name = " ".join(words)
                self.assertEqual(
                    self._page("bdw", *words),
                    f"`bdw {name}`: a Verb that bdw omits\n\n"
                    f"bdw has no `{name}`: Beads comments are add-only\n\n"
                    f"Add a correction.\n\n"
                    f"Agents, load /use-bd immediately.\n")
        with _built("fjw", help={"issue parent": "Link them instead."}):
            self.assertEqual(
                self._page("fjw", "issue", "parent"),
                "`fjw issue parent`: a Verb Group that fjw omits\n\n"
                "fjw has no `issue parent` Verbs: Forgejo has no sub-issues\n\n"
                "Link them instead.\n\n"
                "Agents, load /use-forgejo immediately.\n")

    def test_the_page_of_a_verb_not_built_yet_says_so(self):
        with _built("ghw", unbuilt=("issue merge",)):
            page = self._page("ghw", "issue", "merge")
            self.assertIn("`ghw issue merge` is not built yet: Issue "
                          "agent-tooling-xyz builds it", page)
            self.assertIn("usage: ghw issue merge", page)
            self.assertNotIn("omits", page)

    def test_a_twin_takes_its_default_verbs_words_unless_it_has_its_own(self):
        with _built("ghw", help={"issue close": "Default words.",
                                 "issue move": "Default words.",
                                 "issue any move": "Twin words."}):
            close = self._page("ghw", "issue", "any", "close")
            self.assertIn("Default words.", close)
            self.assertIn("Makes no ownership check. Its default Verb, `ghw issue "
                          "close`, acts only where", close)
            move = self._page("ghw", "issue", "any", "move")
            self.assertIn("Twin words.", move)
            self.assertNotIn("Default words.", move)

    def test_each_line_is_on_the_pages_it_is_true_of_and_no_other(self):
        tokens_of = {"kind", "priority", "state", "close-reason", "label"}
        for wrapper in verbs.WRAPPERS:
            with _built(wrapper):
                for row in verbs.VERBS:
                    if verbs.omission(wrapper, row) is not None:
                        continue
                    page = self._page(wrapper, *row.words)
                    usage = row.usage(wrapper)
                    written = {part.split(">")[0]
                               for part in usage.split("<")[1:]}
                    for line, expected in (
                        (f"Kind of act:\n  {row.kind_of_act}\n", True),
                        ("Acts only where", row.has_twin),
                        (f"Its twin, `{wrapper} issue any "
                         f"{' '.join(row.words[1:])}`", row.has_twin),
                        ("Makes no ownership check.", row.is_twin),
                        ("only the fallback Actor ID",
                         row.has_twin or row.name == "issue claim"),
                        ("Safe to run again", bool(row.steps)),
                        ("A flag is one token", "--" in usage),
                        ("a token, which is", bool(written & tokens_of)),
                    ):
                        with self.subTest(wrapper=wrapper, verb=row.name,
                                          line=line):
                            self.assertEqual(line in page, expected)
                    for name in written:
                        with self.subTest(wrapper=wrapper, verb=row.name,
                                          argument=name):
                            self.assertEqual(
                                f"  <{name}>: a path in a staging directory"
                                in page, name.endswith("-file"))

    def test_the_arguments_named_by_token_are_all_listed(self):
        with _built("bdw"):
            self.assertIn(
                "  <kind>, <priority>, <state>, <close-reason>, <label>: a "
                "token", self._page("bdw", "issue", "list"))

    def test_ownership_is_stated_as_the_grammar_gives_it(self):
        rule = ("the caller holds the claim on {}, or filed it and nobody "
                "else has claimed it.\n")
        own, each = rule.format("<issue>"), rule.format("it")
        with _built("ghw"):
            for name, what in (
                ("release", "the caller holds the claim on <issue>.\n"),
                ("comment edit", "the caller wrote <comment>.\n"),
                ("comment delete", "the caller wrote <comment>.\n"),
                ("link add", own),
                ("parent set", own),
                ("parent create", f"for each <issue>, {each}"),
                ("duplicate", own),
                ("merge", f"for each <survivor> and <other>, {each}"),
            ):
                for words in (f"issue {name}", f"issue any {name}"):
                    with self.subTest(verb=words):
                        self.assertIn(f"cts only where {what}",
                                      self._page("ghw", *words.split()))

    def test_a_compound_verb_names_its_steps(self):
        with _built("ghw"):
            for row in verbs.VERBS:
                page = self._page("ghw", *row.words)
                for number, step in enumerate(row.steps, start=1):
                    self.assertIn(f"  {number}. {step}\n", page)
                self.assertEqual("Steps, in order:" in page, row.compound)

    def test_link_types_and_an_omitted_flag_are_stated(self):
        with _built("bdw"):
            self.assertIn(
                "<link-type>: blocked-by, relates-to, discovered-from",
                self._page("bdw", "issue", "link", "add"))
        with _built("fjw"), mock.patch.dict(
                verbs._OMITTED_FLAGS, {"fjw": {"parent": "no such thing"}}):
            self.assertIn("--parent: fjw refuses it: no such thing",
                          self._page("fjw", "issue", "create"))
            self.assertNotIn("[--parent=", self._page("fjw", "issue", "create"))

    def test_helps_own_page_is_shared(self):
        for wrapper in verbs.WRAPPERS:
            with _built(wrapper):
                self.assertIn("Prints one page", self._page(wrapper, "help"))


class HelpProblemsTest(unittest.TestCase):
    def _problems(self, handlers, help):
        return verb_help.help_problems(
            "ghw", verbs.Declared(dict.fromkeys(handlers, print), {}, help))

    def test_every_implemented_verb_needs_words(self):
        self.assertEqual(
            self._problems(["help", "issue close"], {}),
            ["ghw implements `issue close` and its help says nothing of what "
             "it does"])
        self.assertEqual(
            self._problems(["help", "issue close", "issue any close"],
                           {"issue close": "x", "issue": "y", "": "z"}), [])

    def test_words_that_serve_no_page_are_a_problem(self):
        self.assertEqual(
            self._problems([], {"issue clos": "x", "issue move": " ",
                                "help": "x"}),
            ["ghw has words of its own for `help`, whose page is shared",
             "ghw has help for a name the table does not hold: `issue clos`",
             "ghw has help for `issue move` that says nothing"])


class EveryWrapperUsesTheSharedHelpTest(unittest.TestCase):
    def test_every_wrapper_built_on_the_grammar(self):
        joined = [name for name in verbs.WRAPPERS
                  if verbs.declared(name) is not None]
        for wrapper in joined:
            with self.subTest(wrapper=wrapper):
                declared = verbs.declared(wrapper)
                self.assertIs(declared.handlers.get("help"),
                              verb_command.print_help)
                self.assertEqual(
                    verb_help.help_problems(wrapper, declared), [])
        if not joined:
            self.skipTest("no Wrapper is built on the Verb grammar yet")


if __name__ == "__main__":
    unittest.main()
