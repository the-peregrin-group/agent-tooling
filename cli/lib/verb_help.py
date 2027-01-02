"""Help pages for the Verb grammar, laid out from the shared Verb table.

`<wrapper> help [<word>...]` prints one page: the Wrapper's, a Verb
Group's, or a Verb's (docs/projects/verb-grammar/proposal.md, "Help and
errors"). Everything a page can say from the table is written here, once,
so a page has the same layout on every Wrapper and cannot disagree with
what runs. A Wrapper adds only its own words: what a Verb does and
guarantees on its platform (HELP in its handlers module).

  page()          -- the page that words name.
  help_problems() -- what keeps a Wrapper's HELP from serving its Verbs.

It prints nothing and never exits; lib.verb_command does both.
"""

from __future__ import annotations

from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple, Union

from lib import verbs
from lib.verbs import Declared, Group, Verb

_ANY = ("issue", "any")

# What `help` itself does is the same on every Wrapper, so its words are
# not a Wrapper's to write.
_HELP_WORDS = (
    "Prints one page: for the Wrapper (no words), for a Verb Group, or for a\n"
    "Verb. It reads no tracker. A word it does not know prints no page."
)


def page(wrapper: str, words: Sequence[str], declared: Declared) -> str:
    """The help page `words` name on `wrapper`, without a last newline.

    Raises UsageError at the first word that names nothing.
    """
    node = verbs.lookup(wrapper, words)
    reason = verbs.omission(wrapper, node)
    if reason is not None:
        blocks = _omitted_page(wrapper, node, reason, declared)
    elif isinstance(node, Group):
        blocks = _group_page(wrapper, node, declared)
    else:
        blocks = _verb_page(wrapper, node, declared)
    blocks.append(verbs.WRAPPERS[wrapper].skill_line)
    return "\n\n".join(block for block in blocks if block)


def help_problems(wrapper: str, declared: Declared) -> List[str]:
    """What keeps the Wrapper's own words from serving its Verbs, one line
    each: words for a name the table does not hold, words that are blank,
    and a Verb it implements with no words on its page. A twin's page
    takes its default Verb's words, so it needs none of its own."""
    names = {row.name for row in verbs.VERBS} | {
        " ".join(row.words[:count])
        for row in verbs.VERBS for count in range(len(row.words))}
    problems = []
    for name, text in sorted(declared.help.items()):
        if name not in names:
            problems.append(f"{wrapper} has help for a name the table does "
                            f"not hold: `{name}`")
        elif name == "help":
            problems.append(f"{wrapper} has words of its own for `help`, "
                            f"whose page is shared")
        elif not (isinstance(text, str) and text.strip()):
            problems.append(f"{wrapper} has help for `{name}` that says "
                            f"nothing")
    for row in verbs.VERBS:
        if (row.name in declared.handlers and row.name != "help"
                and not _verb_words(row, declared)):
            problems.append(f"{wrapper} implements `{row.name}` and its help "
                            f"says nothing of what it does")
    return problems


# ---------------------------------------------------------------------------
# The three kinds of page
# ---------------------------------------------------------------------------

def _verb_page(wrapper: str, row: Verb, declared: Declared) -> List[str]:
    blocks = [f"`{_call(wrapper, row)}`: a Verb"]
    issue = declared.unbuilt.get(row.name)
    if issue is not None:
        blocks.append(not_built(wrapper, row, issue))
    blocks += [
        f"usage: {row.usage(wrapper)}",
        _verb_words(row, declared),
        _section("Kind of act", [row.kind_of_act]),
        _section("Steps, in order",
                 [f"{number}. {step}"
                  for number, step in enumerate(row.steps, start=1)]
                 + (["Safe to run again after a partial failure."]
                    if row.compound else [])),
        _section("Whose Issue", _ownership(wrapper, row)),
        _section("Arguments", _arguments(wrapper, row)),
    ]
    return blocks


def _group_page(wrapper: str, group: Group, declared: Declared) -> List[str]:
    beneath = _beneath(group.words)
    within_any = group.words[:len(_ANY)] == _ANY
    present = [row for row in beneath if verbs.omission(wrapper, row) is None]
    built = [row for row in present if row.name not in declared.unbuilt]
    twinned = any(row.has_twin for row in present)
    title = (f"`{_call(wrapper, group)}`: a Verb Group, which runs nothing itself"
             if group.words else f"`{wrapper}`: a Wrapper, whose Verbs are below")
    return [
        title,
        _words(group.name, declared),
        _section("Verbs", [row.usage(wrapper) for row in built
                           if within_any or not row.is_twin]),
        # The twins take the same arguments, so they are listed on the
        # pages of their own Verb Group and only pointed to elsewhere.
        "" if not twinned else _section(
            "Twins, which act on any Issue and not only on the caller's own",
            [verbs.help_call(wrapper, _twin_group(group.words))]),
        _section("Not built yet", _by_issue(present, declared.unbuilt)),
        _section(f"What {wrapper} omits", _omitted(wrapper, group)),
        "For one Verb or Verb Group: "
        f"`{verbs.help_call(wrapper, [*group.words, '<word>...'])}`",
    ]


def _omitted_page(wrapper: str, node: Union[Verb, Group], reason: str,
                  declared: Declared) -> List[str]:
    if isinstance(node, Group):
        what, noun, words = "a Verb Group", " Verbs", _words(node.name, declared)
    else:
        what, noun, words = "a Verb", "", _verb_words(node, declared)
    return [
        f"`{_call(wrapper, node)}`: {what} that {wrapper} omits",
        f"{wrapper} has no `{node.name}`{noun}: {reason}",
        words,
    ]


def not_built(wrapper: str, row: Verb, issue: str) -> str:
    """That `row` is in the grammar and not built yet, worded so that it
    cannot be read as an omission."""
    return (f"`{_call(wrapper, row)}` is not built yet: Issue {issue} "
            f"builds it")


# ---------------------------------------------------------------------------
# What the pages are made of
# ---------------------------------------------------------------------------

def _call(wrapper: str, node: Union[Verb, Group]) -> str:
    return " ".join([wrapper, *node.words])


def _section(title: str, lines: Iterable[str]) -> str:
    lines = list(lines)
    return "\n".join([f"{title}:", *(f"  {line}" for line in lines)]) if lines else ""


def _words(name: str, declared: Declared) -> str:
    return declared.help.get(name, "").strip()


def _verb_words(row: Verb, declared: Declared) -> str:
    """The Wrapper's words for a Verb; a twin with none takes its default
    Verb's, since it does the same without the check."""
    if row.name == "help":
        return _HELP_WORDS
    return _words(row.name, declared) or (
        _words(row.default, declared) if row.default else "")


def _beneath(words: Tuple[str, ...]) -> List[Verb]:
    return [row for row in verbs.VERBS if row.words[:len(words)] == words]


def _twin_group(words: Tuple[str, ...]) -> Tuple[str, ...]:
    """The Verb Group that holds the twins of the Verbs beneath `words`."""
    return (*_ANY, *words[1:])


def _ownership(wrapper: str, row: Verb) -> List[str]:
    lines = []
    if row.checks_ownership:
        twin = " ".join([wrapper, *_twin_group(row.words)])
        lines.append("Acts only on what is the caller's own. Its twin, "
                     f"`{twin}`, makes no such check.")
    if row.default:
        lines.append("Acts whether or not it is the caller's own: the twin of "
                     f"`{wrapper} {row.default}`, which checks.")
    if row.refuses_fallback_actor:
        lines.append("Refuses a session that has only the fallback Actor ID.")
    return lines


def _arguments(wrapper: str, row: Verb) -> List[str]:
    """What the usage line cannot say of the arguments themselves."""
    slots = row.slots_for(wrapper)
    flags = [flag for flag in row.flags
             if verbs.flag_omission(wrapper, flag.name) is None]
    written = {slot.usage.rstrip(".") for slot in slots} | {
        flag.value for flag in flags}
    lines = []
    named = [f"<{name}>" for name in verbs.TOKEN_SLOTS if f"<{name}>" in written]
    if named:
        lines.append(
            f"{', '.join(named)}: a token, which is the name in lowercase, "
            "each run of characters other than ASCII letters, digits, `.`, "
            "`_`, `:`, and `/` turned into one hyphen, and no hyphen left at "
            f"either end. `{wrapper} orient` lists the Tracker Schema's.")
    if any(slot.name == "link-type" for slot in slots):
        lines.append(f"<link-type>: {', '.join(verbs.LINK_TYPES[wrapper])}")
    for slot in slots:
        if slot.kind == verbs.FILE:
            lines.append(f"<{slot.name}>: a path in a staging directory, "
                         "/tmp/claude/ or ~/.claude/jobs/<job-id>/tmp/")
    if flags:
        lines.append("A flag is one token, after every other argument.")
    for flag in row.flags:
        reason = verbs.flag_omission(wrapper, flag.name)
        if reason is not None:
            lines.append(f"--{flag.name}: {wrapper} refuses it: {reason}")
    return lines


def _by_issue(rows: Iterable[Verb], unbuilt: Mapping[str, str]) -> List[str]:
    """The Verbs of `rows` not built yet, one line per Issue."""
    found: Dict[str, List[str]] = {}
    for row in rows:
        if row.name in unbuilt:
            found.setdefault(unbuilt[row.name], []).append(f"`{row.name}`")
    return [f"Issue {issue} builds: {', '.join(names)}"
            for issue, names in found.items()]


def _omitted(wrapper: str, group: Group) -> List[str]:
    """What `wrapper` omits beneath `group`, one line each: a Verb Group
    it omits whole is listed once, with the Verbs in it."""
    lines = []
    for word in group.children:
        node = verbs.lookup(wrapper, [*group.words, word])
        reason: Optional[str] = verbs.omission(wrapper, node)
        if reason is not None:
            held = (f" ({', '.join(node.children)})"
                    if isinstance(node, Group) else "")
            lines.append(f"`{node.name}`{held}: {reason}")
        elif isinstance(node, Group):
            lines.extend(_omitted(wrapper, node))
    return lines
