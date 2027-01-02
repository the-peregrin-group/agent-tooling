"""The one reader for the subset of TOML the Machine Config files use.

The system interpreter is Python 3.9, which has no tomllib, so a Wrapper
whose Machine Config is TOML reads it through parse():

    top = "level"                  # a top-level key, before any table
    [table]
    text = "a string"              # no escape sequences
    number = 2222                  # a decimal integer
    flag = true
    names = ["one", "two"]         # strings only; may span lines

parse() returns the top-level keys, with each table as a dict under its
name. It knows nothing of what a file should hold: which keys and tables
are allowed, and of what type, is its caller's to check.

- Anything else is refused, never guessed at. One bad line refuses the
  whole file: the keys after a line that cannot be read may belong to a
  table other than the one they seem to, and these files say which repo,
  account, or host a Wrapper may act on. What a refusal means (an exit
  code, a push not made) is the caller's.
- An error names the line and never quotes the file, which may hold a
  credential or a private host.
- A file parse() accepts is valid TOML, and tomllib reads the same from
  it, with one exception: the dots in a table's name are part of the name,
  so [docs.site] is one table called "docs.site" and not a table inside
  another. Roster labels may hold dots.
"""

from __future__ import annotations

import re


class TOMLSubsetError(ValueError):
    """The text is outside the subset; the message says where and how."""


# What TOML allows nowhere in a file, comments included.
_CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
_SPACE = re.compile(r"[ \t]*")
_LINE_END = re.compile(r"[ \t]*(?:#[^\n]*)?(?:\n|\Z)")
# What may stand between two items of an array.
_ARRAY_GAP = re.compile(r"(?:[ \t\n]|#[^\n]*)*")
_HEADER = re.compile(r"\[[ \t]*([A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*)[ \t]*\]")
_KEY = re.compile(r"([A-Za-z0-9_-]+)[ \t]*=[ \t]*")
_STRING = re.compile(r'"([^"\\\n]*)"')
_ESCAPE = re.compile(r'"[^"\\\n]*\\')
# A number or a boolean: everything up to a space, a comment, or the end.
_BARE = re.compile(r"[^ \t\n#]*")
_INTEGER = re.compile(r"[+-]?(?:0|[1-9](?:_?[0-9])*)")


def parse(text: str) -> dict:
    """The keys and tables in `text`; TOMLSubsetError on anything outside
    the subset."""
    text = text.replace("\r\n", "\n")
    control = _CONTROL.search(text)
    if control is not None:
        raise _error(text, control.start(), "a control character")
    top: dict = {}
    table = top
    at = 0
    while at < len(text):
        blank = _LINE_END.match(text, at)
        if blank is not None:
            at = blank.end()
            continue
        at = _SPACE.match(text, at).end()
        if text[at] == "[":
            header = _HEADER.match(text, at)
            if header is None:
                raise _error(text, at, "expected a table header, [name]")
            name = header.group(1)
            if name in top:
                raise _error(text, at, "duplicate table, or a table named "
                                       "like a top-level key")
            table = top[name] = {}
            at = _end_of_line(text, header.end(), "the table header")
            continue
        key = _KEY.match(text, at)
        if key is None:
            raise _error(text, at, "expected '[table]' or 'key = value'")
        if key.group(1) in table:
            raise _error(text, at, "duplicate key")
        value, end = _value(text, key.end())
        table[key.group(1)] = value
        at = _end_of_line(text, end, "the value")
    return top


def _value(text: str, at: int) -> tuple:
    """The value that starts at `at`, and where it ends."""
    if text.startswith('"', at):
        return _string(text, at)
    if text.startswith("[", at):
        return _array(text, at)
    bare = _BARE.match(text, at)
    word = bare.group()
    if word in ("true", "false"):
        return word == "true", bare.end()
    if _INTEGER.fullmatch(word):
        return int(word), bare.end()
    raise _error(text, at, "the value is outside the supported TOML subset "
                           "(a quoted string, an integer, true or false, or "
                           "an array of quoted strings)")


def _string(text: str, at: int) -> tuple:
    string = _STRING.match(text, at)
    if string is not None:
        return string.group(1), string.end()
    if _ESCAPE.match(text, at):
        raise _error(text, at, "escape sequences are outside the supported "
                               "TOML subset")
    raise _error(text, at, "unterminated string")


def _array(text: str, at: int) -> tuple:
    start = at
    items: list = []
    at = _ARRAY_GAP.match(text, at + 1).end()
    while not text.startswith("]", at):
        if at == len(text):
            raise _error(text, start, "unterminated array")
        if text[at] != '"':
            raise _error(text, at, "an array may hold only quoted strings")
        item, at = _string(text, at)
        items.append(item)
        at = _ARRAY_GAP.match(text, at).end()
        if text.startswith(",", at):
            at = _ARRAY_GAP.match(text, at + 1).end()
        elif at < len(text) and text[at] != "]":
            raise _error(text, at, "expected ',' or ']' in an array")
    return items, at + 1


def _end_of_line(text: str, at: int, after: str) -> int:
    """Where the next line starts, when only a comment is left on this one."""
    end = _LINE_END.match(text, at)
    if end is None:
        raise _error(text, at, f"unexpected content after {after}")
    return end.end()


def _error(text: str, at: int, problem: str) -> TOMLSubsetError:
    line = text.count("\n", 0, at) + 1
    return TOMLSubsetError(f"line {line}: {problem}")
