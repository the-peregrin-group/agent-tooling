"""Run one invocation of a Wrapper built on the Verb grammar.

The Wrapper's command is this call:

    sys.exit(verb_command.run("ghw", sys.argv[1:]))

A command that keeps calls of its own beside the grammar's takes those
out first.

run() reads the invocation from the shared Verb table, runs the handler
the Wrapper declares for the Verb (verbs.declared), and prints every
usage error in one shape on stderr, so the same mistake reads the same on
every Wrapper (docs/projects/verb-grammar/proposal.md, "Help and errors"):

    error: <what is wrong>
    usage: <the Verb's usage line, where a Verb was reached>
    help: <the help call to run next, where there is one>
    Agents, load /<skill> immediately.

The last line follows every ending that is not 0, whoever printed the
rest, so no refusal leaves it out. Only a crash does: it is a defect, and
ends in its traceback.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from typing import Mapping, Optional, Sequence, Tuple, Union

from lib import plan, staging, tokens, verb_arguments, verb_help, verbs
from lib.verbs import UsageError, Verb

_Value = Union[str, Tuple[str, ...]]


@dataclass(frozen=True)
class Call:
    """What a handler is given: the Verb as invoked, its arguments parsed.

    A handler takes one Call and returns the exit code, or None when the
    Verb did what it was asked. It raises usage_error() for a call the
    caller must change, and may let a lib.tokens.TokenError or a
    lib.staging.StagingPathError pass: each becomes that refusal. One
    handler can serve a default Verb and its twin: `verb.checks_ownership`
    tells them apart.
    """
    wrapper: str
    verb: Verb
    values: Mapping[str, _Value]
    flags: Mapping[str, _Value]

    def usage_error(self, message: str) -> UsageError:
        """A refusal of this call, for the handler to raise."""
        return verbs.usage_error(self.wrapper, self.verb, message)


def print_help(call: Call) -> None:
    """The handler of `help`, which every Wrapper declares for it."""
    declared = verbs.declared(call.wrapper)
    print(verb_help.page(call.wrapper, call.values["word"], declared))


def run(wrapper: str, argv: Sequence[str]) -> int:
    """Run `argv`, everything after the Wrapper's own name, and return
    what the command exits with."""
    try:
        code = _run(wrapper, argv)
    except UsageError as error:
        print(error, file=sys.stderr)
        code = plan.EXIT_CALLER_ERROR
    except SystemExit as stop:
        # Shared code that refuses by exiting, in words of its own
        # (lib.staging's resolve_staging_path, say).
        code = stop.code
        if isinstance(code, str):
            print(code, file=sys.stderr)
            code = plan.EXIT_BROKEN
    if code is None:
        return plan.EXIT_OK
    if code != plan.EXIT_OK:
        print(verbs.WRAPPERS[wrapper].skill_line, file=sys.stderr)
    return code


def _run(wrapper: str, argv: Sequence[str]) -> Optional[int]:
    verb, rest = verbs.walk(wrapper, argv)
    declared = verbs.declared(wrapper)
    if declared is None:
        raise RuntimeError(f"{wrapper} names no handlers module in "
                           f"verbs.WRAPPERS, so it has no Verb to run")
    issue = declared.unbuilt.get(verb.name)
    if issue is not None:
        raise UsageError(verb_help.not_built(wrapper, verb, issue),
                         help=verbs.help_call(wrapper, verb.words))
    arguments = verb_arguments.parse(wrapper, verb, rest)
    call = Call(wrapper, verb, arguments.values, arguments.flags)
    try:
        return declared.handlers[verb.name](call)
    except (tokens.TokenError, staging.StagingPathError) as error:
        raise call.usage_error(str(error)) from error
