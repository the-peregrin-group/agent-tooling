"""The token of a Tracker Schema name: its one spelling in a command.

A command names an Issue State, Issue Kind, Issue Priority, Close Reason,
or label by the token of the name the repo's Tracker Schema declares, and
never by the name itself (the Verb grammar,
docs/projects/verb-grammar/proposal.md, "Arguments and flags"). A name
with a space in it has one spelling for each way a shell can quote it, and
a Permission rule can pin only one; its token has exactly one.

Every Wrapper derives tokens here, so a value cannot have two spellings.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, Iterable, List, Mapping, Tuple

# Only A-Z are lowercased. str.lower() would also fold a few non-ASCII
# characters to ASCII letters (the Kelvin sign to 'k'), so which names
# share a token would turn on the interpreter's Unicode tables.
_ASCII_LOWER = {ordinal: ordinal + 32 for ordinal in range(ord("A"), ord("Z") + 1)}

# What a token keeps besides the hyphen: ASCII letters and digits, and
# the four marks label names use ('area:wrappers', 'scope/value', 'v1.2',
# 'needs_review'). None is special to a shell.
_OUTSIDE_A_TOKEN = re.compile(r"[^a-z0-9._:/]+")


def token_of(name: str) -> str:
    """The token of `name`: the name in lowercase, with each run of
    characters other than ASCII letters, digits, '.', '_', ':', and '/'
    turned into one hyphen, and no hyphen left at either end.

    'In review' is 'in-review', 'P1' is 'p1', and 'area:wrappers' is
    itself. The result is empty for a name that holds none of the kept
    characters; such a name cannot be named in a command."""
    return _OUTSIDE_A_TOKEN.sub("-", name.translate(_ASCII_LOWER)).strip("-")


def is_token(value: str) -> bool:
    """True when `value` is in token form: non-empty and its own token."""
    return bool(value) and token_of(value) == value


@dataclass(frozen=True)
class TokenIndex:
    """The names of one closed set, by token.

    names -- token to name, for each token exactly one name has.
    shared -- token to the names that share it, in the order given.
    empty -- the names whose token is empty.

    `shared` and `empty` are problems in whatever declared the names: no
    command can name those values.
    """
    names: Mapping[str, str]
    shared: Mapping[str, Tuple[str, ...]]
    empty: Tuple[str, ...]


def index(names: Iterable[str]) -> TokenIndex:
    """Index `names` by token. A name given twice counts once."""
    by_token: Dict[str, List[str]] = {}
    empty: List[str] = []
    for name in dict.fromkeys(names):
        token = token_of(name)
        if token:
            by_token.setdefault(token, []).append(name)
        else:
            empty.append(name)
    return TokenIndex(
        names={token: found[0] for token, found in by_token.items()
               if len(found) == 1},
        shared={token: tuple(found) for token, found in by_token.items()
                if len(found) > 1},
        empty=tuple(empty),
    )


class TokenError(Exception):
    """A value that names nothing in its closed set. The message says what
    to write instead where that can be told."""


def name_for(value: str, known: TokenIndex, what: str) -> str:
    """The name in `known` that the token `value` stands for.

    `what` says what the closed set holds, in the singular ('Issue State',
    'label'), for the message. Raises TokenError when `value` is not the
    token of exactly one name: a Wrapper accepts the token and nothing
    else, and the refusal names the token wherever the value given is a
    name, or a near spelling of one, whose token is known.
    """
    if value in known.names:
        return known.names[value]
    if value in known.shared:
        rivals = ", ".join(repr(name) for name in known.shared[value])
        raise TokenError(
            f"{value!r} is the token of more than one {what} ({rivals}), "
            f"so it names none of them"
        )
    token = token_of(value)
    if token in known.names:
        raise TokenError(
            f"name the {what} by its token: write {token!r}, not {value!r}"
        )
    if token in known.shared:
        rivals = ", ".join(repr(name) for name in known.shared[token])
        raise TokenError(
            f"name the {what} by its token; {token!r} is the token of "
            f"more than one ({rivals}), so it names none of them"
        )
    listed = ", ".join(sorted(known.names)) or "none"
    raise TokenError(f"no {what} has the token {value!r}; the tokens are: {listed}")
