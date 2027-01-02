"""The shared argument parser: it tells a flag from a positional.

Every Verb of the Verb grammar parses its Wrapper Arguments here, so the
rule is one rule (docs/projects/verb-grammar/proposal.md, "Arguments and
flags"; the Argument contract in docs/index.md):

- A required argument is positional, and no positional is optional.
- An optional argument is a flag, written `--name=value` as one token,
  after every positional. Everything before the first token that begins
  with `--` is a positional, and everything from it on must be a flag the
  Verb defines.
- On a Verb that takes a list and then a file, the file is the last
  positional and the list is what comes before it, so a flag never ends
  the list early.
- No value begins with '-', positional or a flag's.

The parser settles shape, and holds a value only to a closed set the
table itself defines: a flag's choices, and a Wrapper's link types. What
any other value means (a token the Tracker Schema declares, an Issue that
exists, a file in a staging directory) is each Verb's to check.

Like the hand-parsed Verbs, it does not use argparse, which accepts flags
among the positionals.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Mapping, Sequence, Tuple, Union

from lib import verbs
from lib.verbs import Verb

_Value = Union[str, Tuple[str, ...]]


@dataclass(frozen=True)
class Arguments:
    """A Verb's arguments, told apart.

    values -- each positional by its name in the usage line: a string, or
      a tuple for the one that repeats ('<issue>...').
    flags -- each flag given, by name: a string, or a tuple for a
      repeatable one. A flag that was not given is absent.
    """
    values: Mapping[str, _Value]
    flags: Mapping[str, _Value]


def parse(wrapper: str, verb: Verb, arguments: Sequence[str]) -> Arguments:
    """Parse the Wrapper Arguments of `verb` as invoked on `wrapper`:
    what verbs.walk() left after the Verb's words.

    Raises UsageError, with the Verb's usage line and its help call, for
    anything the usage line does not define.
    """
    if wrapper not in verbs.WRAPPERS:
        raise KeyError(f"not a Wrapper of the Verb grammar: {wrapper!r}")
    if isinstance(arguments, str):
        raise TypeError("a Verb's arguments are a list, not a string")
    first_flag = next(
        (position for position, token in enumerate(arguments)
         if token.startswith("--")), len(arguments))
    try:
        # The flags are read before the positionals are counted: a flag
        # the Verb does not define, or one put among the positionals, is
        # what the caller has to change, and the count it upsets is not.
        flags = _flags(wrapper, verb, arguments[first_flag:])
        values = _positionals(wrapper, verb, arguments[:first_flag])
        _link_type(wrapper, values)
        return Arguments(values=values, flags=flags)
    except _Refusal as refusal:
        raise verbs.usage_error(wrapper, verb, str(refusal)) from None


class _Refusal(Exception):
    """What is wrong with the arguments, before the usage line is added."""


def _positionals(wrapper: str, verb: Verb,
                 tokens: Sequence[str]) -> Dict[str, _Value]:
    for token in tokens:
        if not token:
            raise _Refusal("an empty argument names nothing")
        if token.startswith("-"):
            # Never taken as a value: no Issue ID, token, or word begins
            # with '-', and a path that does has another spelling.
            raise _Refusal(
                f"{token!r} is not an argument: no value begins with '-'. "
                f"A flag is written --name=value, after every positional, "
                f"and a file whose name begins with '-' is written with "
                f"'./' before it"
            )
    slots = verb.slots_for(wrapper)
    repeating = next(
        (position for position, slot in enumerate(slots) if slot.repeats),
        None)
    if repeating is None:
        if len(tokens) != len(slots):
            raise _Refusal(_count(verb, len(slots), "exactly", len(tokens)))
        return {slot.name: token for slot, token in zip(slots, tokens)}
    # One slot takes a list; the slots after it are filled from the end.
    after = len(slots) - repeating - 1
    fewest = len(slots) - (1 if slots[repeating].optional else 0)
    if len(tokens) < fewest:
        raise _Refusal(_count(verb, fewest, "at least", len(tokens)))
    head, rest = tokens[:repeating], tokens[repeating:]
    listed, tail = rest[:len(rest) - after], rest[len(rest) - after:]
    values: Dict[str, _Value] = {
        slot.name: token for slot, token in zip(slots[:repeating], head)}
    values[slots[repeating].name] = tuple(listed)
    values.update(
        (slot.name, token) for slot, token in zip(slots[repeating + 1:], tail))
    return values


def _link_type(wrapper: str, values: Mapping[str, _Value]) -> None:
    """Hold a `<link-type>` to the Wrapper's own: the one closed set the
    table defines, where every other is the repo's Tracker Schema's."""
    given = values.get("link-type")
    known = verbs.LINK_TYPES[wrapper]
    if given is None or given in known:
        return
    elsewhere = [other for other, theirs in verbs.LINK_TYPES.items()
                 if given in theirs]
    why = (f"{given!r} is a link type of {', '.join(elsewhere)}, which "
           f"{wrapper}'s platform does not have" if elsewhere
           else f"{given!r} is not a link type")
    raise _Refusal(f"{why}; {wrapper}'s link types: {', '.join(known)}")


def _count(verb: Verb, wanted: int, how: str, given: int) -> str:
    plural = "" if wanted == 1 else "s"
    return (f"`{verb.name}` takes {how} {wanted} positional "
            f"argument{plural}, and got {given}")


def _flags(wrapper: str, verb: Verb, tokens: Sequence[str]) -> Dict[str, _Value]:
    given: Dict[str, List[str]] = {}
    for token in tokens:
        if not token.startswith("--"):
            raise _Refusal(
                f"{token!r} comes after a flag: every positional comes "
                f"before the first flag"
            )
        name, equals, value = token[2:].partition("=")
        if name == "help":
            raise _Refusal("help is a Verb of its own, never a flag")
        flag = verb.flag(name)
        if flag is None:
            known = ", ".join(f"--{each.name}" for each in verb.flags)
            raise _Refusal(
                f"`{verb.name}` has no flag {'--' + name!r}; "
                + (f"its flags: {known}" if known else "it takes no flags")
            )
        reason = verbs.flag_omission(wrapper, name)
        if reason is not None:
            raise _Refusal(f"{wrapper} has no --{name}: {reason}")
        if not equals or not value:
            raise _Refusal(
                f"a flag is written --name=value as one token: "
                f"--{name}={flag.value}"
            )
        if value.startswith("-"):
            raise _Refusal(
                f"--{name} takes {flag.value}, not {value!r}: no value "
                f"begins with '-'"
            )
        if flag.choices and value not in flag.choices:
            raise _Refusal(f"--{name} takes {flag.value}, not {value!r}")
        if name in given and not flag.repeatable:
            raise _Refusal(f"--{name} is given more than once")
        given.setdefault(name, []).append(value)
    return {
        name: tuple(found) if verb.flag(name).repeatable else found[0]
        for name, found in given.items()
    }
