"""The shared Verb table: every Verb of the Verb grammar, once.

bdw (Beads), ghw (GitHub), and fjw (Forgejo) spell the same issue
operation the same way (docs/projects/verb-grammar/proposal.md, the
contract; docs/projects/verb-grammar/design.md, this code). This module
is the grammar as data, so that no Wrapper carries a copy that can drift:

  VERBS        -- one row per Verb: its words, its arguments in order, its
                  flags, and its kind of act. A new Verb is a new row,
                  agreed in the proposal first; verbs_test.py holds the
                  rows to the proposal's own tables.
  WRAPPERS     -- the three Wrappers: what `<where>` stands for on each,
                  the skill its refusals name, and where its handlers are
                  once it is built on the grammar.
  LINK_TYPES   -- the link types `issue link` takes on each Wrapper.
  omission()   -- why a Wrapper omits a Verb its platform cannot do.
  walk()       -- read an invocation: the Verb its leading words name, and
                  the arguments left over.
  lookup()     -- the Verb or Verb Group that words name, for help.
  usage_error() -- a Verb's own refusal, in the shape of every other.
  coverage_problems() -- what keeps a Wrapper from implementing every row
                  or omitting it with a reason.

It touches no tracker, file, or network, prints nothing, and never exits;
declared() alone imports the module a Wrapper names. lib.verb_arguments
parses what walk() leaves over, lib.verb_help lays out help from the
table, and lib.verb_command runs a whole invocation.
"""

from __future__ import annotations

import difflib
import importlib
import re
from dataclasses import dataclass
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple, Union

# The kind of act, which is what a Permission rule's author weighs.
READ = "read"
ADD = "add"
CHANGE = "change"
DESTROY = "destroy"
ACTS = (READ, ADD, CHANGE, DESTROY)

# The kind of a positional, in the one order the grammar fixes: where the
# Verb acts; values from a closed set; Issue (and comment) IDs; file paths.
WHERE = "where"
VALUE = "value"
ID = "id"
FILE = "file"
# `help` is the one exception to that order: its words are a tail of any
# length.
WORD = "word"
SLOT_ORDER = (WHERE, VALUE, ID, FILE)

# A closed-set value is named by the token of the name the repo's Tracker
# Schema declares (lib.tokens); a link type is the platform's own word.
TOKEN_SLOTS = ("kind", "priority", "state", "close-reason", "label")
_VALUE_SLOTS = frozenset({*TOKEN_SLOTS, "link-type"})
_ID_SLOTS = frozenset(
    {"issue", "other-issue", "canonical", "successor", "survivor", "other",
     "parent", "comment"})


class UsageError(Exception):
    """A call the caller must change (exit 2 under the Exit-code contract).

    message -- what is wrong, in one line.
    usage -- the Verb's usage line on this Wrapper, where a Verb was
      reached.
    help -- the help call to run next, where the message does not already
      say what to write.

    str() is the text a Wrapper prints; lib.verb_command prints it, and
    adds the skill to load.
    """

    def __init__(self, message: str, usage: Optional[str] = None,
                 help: Optional[str] = None) -> None:
        super().__init__(message)
        self.message = message
        self.usage = usage
        self.help = help

    def __str__(self) -> str:
        lines = [f"error: {self.message}"]
        if self.usage:
            lines.append(f"usage: {self.usage}")
        if self.help:
            lines.append(f"help: {self.help}")
        return "\n".join(lines)


@dataclass(frozen=True)
class Slot:
    """One positional of a usage line.

    repeats -- the slot takes one or more values ('<issue>...').
    optional -- with repeats, it takes none or more ('[<word>...]').
    """
    name: str
    kind: str
    repeats: bool = False
    optional: bool = False

    @property
    def usage(self) -> str:
        text = f"<{self.name}>" + ("..." if self.repeats else "")
        return f"[{text}]" if self.optional else text


@dataclass(frozen=True)
class Flag:
    """One optional argument of a Verb, written `--name=value`.

    value -- how a usage line writes the value: '<n>', or the choices.
    choices -- the only values the flag takes, where its set is closed.
    repeatable -- the flag may be given more than once.
    """
    name: str
    value: str
    choices: Tuple[str, ...] = ()
    repeatable: bool = False

    @property
    def usage(self) -> str:
        return f"[--{self.name}={self.value}]" + ("..." if self.repeatable else "")


@dataclass(frozen=True)
class Wrapper:
    """One Wrapper's place in the grammar.

    skill -- the skill that every refusal and help page names.
    where -- the positionals `<where>` stands for on this Wrapper.
    handlers -- the module that holds this Wrapper's handlers, once it is
      built on the grammar (see declared()); None until then.
    """
    name: str
    skill: str
    where: Tuple[str, ...]
    handlers: Optional[str] = None

    @property
    def skill_line(self) -> str:
        """The last line of every refusal and help page."""
        return f"Agents, load /{self.skill} immediately."


@dataclass(frozen=True)
class Declared:
    """What a Wrapper built on the grammar declares of itself.

    handlers -- from the name of each Verb it implements to the callable
      it runs for it (lib.verb_command says how it is called).
    unbuilt -- from the name of each Verb it has not built yet to the ID
      of the Issue that builds it.
    help -- from the name of a Verb or Verb Group ('' for the Wrapper
      itself) to the Wrapper's own words on its help page.
    """
    handlers: Mapping[str, object]
    unbuilt: Mapping[str, str]
    help: Mapping[str, str]


@dataclass(frozen=True)
class Verb:
    """One row of the table.

    words -- the Wrapper Keywords that name the Verb.
    slots -- its positionals, in order, `<where>` unexpanded.
    act -- the kind of act; act_note says where one call is graver.
    steps -- on a compound Verb, the steps it takes, in order.
    has_twin -- an `issue any` twin exists, so this Verb checks that the
      Issue is the caller's.
    default -- on a twin, the name of the Verb it is the twin of.
    """
    words: Tuple[str, ...]
    slots: Tuple[Slot, ...]
    act: str
    act_note: str = ""
    flags: Tuple[Flag, ...] = ()
    steps: Tuple[str, ...] = ()
    has_twin: bool = False
    default: Optional[str] = None

    @property
    def name(self) -> str:
        return " ".join(self.words)

    @property
    def is_twin(self) -> bool:
        return self.default is not None

    @property
    def checks_ownership(self) -> bool:
        """True for a Verb that acts only on an Issue (or a comment) that
        is the caller's: a default Verb that has a twin."""
        return self.has_twin

    @property
    def ownership(self) -> Optional[str]:
        """What must hold for a Verb that checks ownership to act, in the
        words of its usage line; on a twin, what its default Verb checks.
        None for a Verb with no check and no twin."""
        if not (self.has_twin or self.is_twin):
            return None
        names = [slot.name for slot in self.slots]
        if "comment" in names:
            return "the caller wrote <comment>"
        # The Issues whose situation the Verb changes. The others it names
        # (a parent, a link's far end) are never checked.
        checked = [slot for slot in self.slots
                   if slot.name in ("issue", "survivor", "other")]
        named = " and ".join(f"<{slot.name}>" for slot in checked)
        if (self.default or self.name) == "issue release":
            return f"the caller holds the claim on {named}"
        if any(slot.repeats for slot in checked):
            return (f"for each {named}, the caller holds the claim on it, or "
                    f"filed it and nobody else has claimed it")
        return (f"the caller holds the claim on {named}, or filed it and "
                f"nobody else has claimed it")

    @property
    def refuses_fallback_actor(self) -> bool:
        """True for a Verb that refuses a session with only the fallback
        Actor ID that sessions share: each Verb that makes the ownership
        check, and `issue claim`. Each turns on whose Issue it is, and
        that ID cannot say."""
        return self.checks_ownership or self.name == "issue claim"

    @property
    def compound(self) -> bool:
        """True for a Verb made of other Verbs' steps. It names them in
        its help, is safe to run again after a partial failure, and is
        granted as its strictest step would be."""
        return bool(self.steps)

    @property
    def kind_of_act(self) -> str:
        return f"{self.act}; {self.act_note}" if self.act_note else self.act

    @property
    def usage_line(self) -> str:
        """The usage line as the grammar writes it, flags left out."""
        return " ".join([*self.words, *(slot.usage for slot in self.slots)])

    def flag(self, name: str) -> Optional[Flag]:
        return next((flag for flag in self.flags if flag.name == name), None)

    def slots_for(self, wrapper: str) -> Tuple[Slot, ...]:
        """The positionals on `wrapper`, `<where>` expanded to what it
        stands for there."""
        expanded: List[Slot] = []
        for slot in self.slots:
            if slot.kind == WHERE:
                expanded.extend(
                    Slot(name, WHERE) for name in WRAPPERS[wrapper].where)
            else:
                expanded.append(slot)
        return tuple(expanded)

    def usage(self, wrapper: str) -> str:
        """The whole usage line on `wrapper`, flags included, leaving out
        a flag the Wrapper's platform cannot honour."""
        return " ".join([
            wrapper, *self.words,
            *(slot.usage for slot in self.slots_for(wrapper)),
            *(flag.usage for flag in self.flags
              if flag_omission(wrapper, flag.name) is None),
        ])


@dataclass(frozen=True)
class Group:
    """A Verb Group: a run of Wrapper Keywords with Verbs or finer Verb
    Groups beneath it, and never itself a Verb. The root, the Wrapper
    itself, is the Group with no words."""
    words: Tuple[str, ...]
    children: Tuple[str, ...]

    @property
    def name(self) -> str:
        return " ".join(self.words)


# ---------------------------------------------------------------------------
# The table
# ---------------------------------------------------------------------------

_SLOT_PATTERN = re.compile(r"^(\[)?<([a-z-]+)>(\.\.\.)?(\])?$")


def _slot(text: str) -> Slot:
    match = _SLOT_PATTERN.match(text)
    if not match or bool(match.group(1)) != bool(match.group(4)):
        raise ValueError(f"not a positional of a usage line: {text!r}")
    name = match.group(2)
    if name == "where":
        kind = WHERE
    elif name == "word":
        kind = WORD
    elif name in _VALUE_SLOTS:
        kind = VALUE
    elif name in _ID_SLOTS:
        kind = ID
    elif name.endswith("-file"):
        kind = FILE
    else:
        raise ValueError(f"a positional of no known kind: {text!r}")
    return Slot(name, kind, repeats=bool(match.group(3)),
                optional=bool(match.group(1)))


def _flag(name: str, value: str, repeatable: bool = False) -> Flag:
    """A flag whose value is written `<what>`, or whose set of values is
    closed and written `a|b`."""
    choices = () if value.startswith("<") else tuple(value.split("|"))
    return Flag(name, value, choices, repeatable)


def _verb(usage: str, act: str, note: str = "", flags: Tuple[Flag, ...] = (),
          steps: Tuple[str, ...] = (), twin: bool = False) -> Verb:
    """A row, from its usage line as the proposal writes it."""
    parts = usage.split()
    first_slot = next((position for position, part in enumerate(parts)
                       if part[0] in "<["), len(parts))
    return Verb(
        words=tuple(parts[:first_slot]),
        slots=tuple(_slot(part) for part in parts[first_slot:]),
        act=act, act_note=note, flags=flags, steps=steps, has_twin=twin,
    )


# The filters of `issue list`: every one is a flag.
_LIST_FILTERS = (
    _flag("state", "<state>", repeatable=True),
    _flag("kind", "<kind>"),
    _flag("priority", "<priority>"),
    _flag("label", "<label>"),
    _flag("parent", "<issue>"),
    _flag("close-reason", "<close-reason>"),
    _flag("claimed", "yes|no|mine"),
    _flag("human-input", "yes|no"),
    _flag("closed", "only|include"),
    _flag("ready", "yes"),
    _flag("limit", "<n>"),
)

# The flags of `issue create`, which `issue parent create` takes too.
_CREATE_FLAGS = (
    _flag("label", "<label>", repeatable=True),
    _flag("parent", "<issue>"),
    _flag("blocked-by", "<issue>", repeatable=True),
)

_OUTSIDE_ANY_GROUP = (
    _verb("help [<word>...]", READ),
    _verb("orient <where>", READ),
)

_ISSUE = (
    _verb("issue show <where> <issue>...", READ,
          flags=(_flag("comments", "<n>"),)),
    _verb("issue list <where>", READ, flags=_LIST_FILTERS),
    _verb("issue search <where> <queries-file>", READ),
    _verb("issue create <where> <kind> <priority> <state> <issue-file>", ADD,
          flags=_CREATE_FLAGS),
    _verb("issue comment add <where> <issue> <comment-file>", ADD),
    _verb("issue comment edit <where> <issue> <comment> <comment-file>",
          CHANGE, twin=True),
    _verb("issue comment delete <where> <issue> <comment>", DESTROY,
          twin=True),
    _verb("issue claim <where> <state> <issue>", CHANGE),
    _verb("issue release <where> <state> <issue> <note-file>", CHANGE,
          twin=True),
    _verb("issue edit title <where> <issue> <title-file>", CHANGE, twin=True),
    _verb("issue edit body <where> <issue> <body-file>", CHANGE, twin=True),
    _verb("issue edit kind <where> <kind> <issue>", CHANGE, twin=True),
    _verb("issue edit priority <where> <priority> <issue>", CHANGE,
          twin=True),
    _verb("issue label add <where> <label> <issue>", ADD, twin=True),
    _verb("issue label remove <where> <label> <issue>", CHANGE, twin=True),
    _verb("issue link add <where> <link-type> <issue> <other-issue>", ADD,
          note="change for a blocking type", twin=True),
    _verb("issue link remove <where> <link-type> <issue> <other-issue>",
          CHANGE, twin=True),
    _verb("issue parent set <where> <issue> <parent>", CHANGE, twin=True),
    _verb("issue parent clear <where> <issue>", CHANGE, twin=True),
    _verb("issue parent create <where> <kind> <priority> <state> <issue>... "
          "<issue-file>", CHANGE, flags=_CREATE_FLAGS,
          steps=("file the parent", "put each named Issue under it"),
          twin=True),
    _verb("issue move <where> <state> <issue> <note-file>", CHANGE,
          twin=True),
    _verb("issue close <where> <close-reason> <issue> <reason-file>", CHANGE,
          twin=True),
    _verb("issue reopen <where> <state> <issue> <reason-file>", CHANGE,
          twin=True),
    _verb("issue duplicate <where> <issue> <canonical> <reason-file>", CHANGE,
          steps=("link the Issue to the canonical one",
                 "close it with the duplicate Close Reason"),
          twin=True),
    _verb("issue supersede <where> <issue> <successor> <reason-file>", CHANGE,
          steps=("link the Issue to its successor",
                 "close it with the superseded Close Reason"),
          twin=True),
    _verb("issue merge <where> <survivor> <other>... <body-file>", DESTROY,
          steps=("rewrite the survivor's description from the file",
                 "close each other Issue, pointing to the survivor"),
          twin=True),
    _verb("issue human-input request <where> <state> <issue> <note-file>",
          CHANGE,
          steps=("mark the Issue", "record who and why",
                 "release the caller's claim, if it holds one",
                 "leave the Issue in the state named"),
          twin=True),
    _verb("issue human-input clear <where> <issue>", CHANGE, twin=True),
    _verb("issue delete <where> <issue>", DESTROY, twin=True),
)

_TRACKER = (
    _verb("tracker plan <where>", READ),
    _verb("tracker apply <where>", CHANGE),
    _verb("tracker prune <where>", DESTROY),
)


def _twin(default: Verb) -> Verb:
    """The `issue any` twin of a default Verb: the same arguments, flags,
    kind of act, and steps, and no check that the Issue is the caller's."""
    return Verb(
        words=("issue", "any", *default.words[1:]), slots=default.slots,
        act=default.act, act_note=default.act_note, flags=default.flags,
        steps=default.steps, default=default.name,
    )


VERBS: Tuple[Verb, ...] = (
    *_OUTSIDE_ANY_GROUP,
    *_ISSUE,
    *(_twin(default) for default in _ISSUE if default.has_twin),
    *_TRACKER,
)

_BY_NAME: Dict[str, Verb] = {row.name: row for row in VERBS}

WRAPPERS: Dict[str, Wrapper] = {
    "bdw": Wrapper(
        "bdw", skill="use-bd",
        # Beads: the workspace is the current directory's `.beads/`, and
        # the Actor comes from the session.
        where=(),
    ),
    "ghw": Wrapper(
        "ghw", skill="use-github",
        # GitHub: the repo, then the Forge identity the call acts as.
        where=("repo", "identity"), handlers="lib.github.handlers",
    ),
    "fjw": Wrapper(
        "fjw", skill="use-forgejo",
        # Forgejo: as ghw.
        where=("repo", "identity"),
    ),
}

# The link types `issue link` takes on each Wrapper: a closed set the
# platform owns, defined here so that a type two platforms share has one
# name on both. `blocked-by` is the shared one and the one that blocks: it
# takes an Issue out of ready work, which is why `issue link add` is a
# change for it and an addition otherwise.
BLOCKED_BY = "blocked-by"
BLOCKING_LINK_TYPES = frozenset({BLOCKED_BY})
LINK_TYPES: Dict[str, Tuple[str, ...]] = {
    "bdw": (BLOCKED_BY, "relates-to", "discovered-from"),
    "ghw": (BLOCKED_BY,),
    "fjw": (BLOCKED_BY,),
}

# A Verb a platform cannot do, which its Wrapper omits, with the reason a
# caller is given. A twin is omitted with its default Verb. An omission is
# agreed in the proposal first ("What differs by platform"), like a row.
_OMITTED_VERBS: Dict[str, Tuple[Tuple[Tuple[str, ...], str], ...]] = {
    "bdw": (
        (("issue comment edit", "issue comment delete"),
         "Beads comments are add-only"),
    ),
    "fjw": (
        (("issue parent set", "issue parent clear", "issue parent create"),
         "Forgejo has no sub-issues"),
    ),
}

# A flag a platform cannot honour, which its Wrapper refuses with the
# reason and never ignores, on every Verb that takes it: wrapper, then
# flag name, then the reason. The proposal agrees none yet.
_OMITTED_FLAGS: Dict[str, Dict[str, str]] = {}


def verb(name: str) -> Verb:
    """The row named `name` ('issue close'). Raises KeyError for a name
    the table does not hold."""
    return _BY_NAME[name]


def omission(wrapper: str, node: Union[Verb, "Group"]) -> Optional[str]:
    """Why `wrapper` omits `node`, or None where its platform can do it.

    A Verb Group is omitted when every Verb beneath it is, so that help
    can list it once and an invocation that stops in it gets the reason.
    """
    if isinstance(node, Group):
        beneath = [omission(wrapper, row) for row in VERBS
                   if node.words and row.words[:len(node.words)] == node.words]
        if beneath and all(beneath):
            return "; ".join(dict.fromkeys(beneath))
        return None
    name = node.default or node.name
    for names, reason in _OMITTED_VERBS.get(wrapper, ()):
        if name in names:
            return reason
    return None


def flag_omission(wrapper: str, flag_name: str) -> Optional[str]:
    """Why `wrapper` refuses the flag named, or None where its platform
    can honour it."""
    return _OMITTED_FLAGS.get(wrapper, {}).get(flag_name)


# ---------------------------------------------------------------------------
# The tree of names
# ---------------------------------------------------------------------------

def _build_tree() -> dict:
    tree: dict = {}
    for row in VERBS:
        node = tree
        for word in row.words[:-1]:
            node = node.setdefault(word, {})
            if isinstance(node, Verb):
                raise ValueError(
                    f"{row.name!r} sits beneath the Verb {node.name!r}")
        if row.words[-1] in node:
            raise ValueError(f"{row.name!r} names a Verb and something else")
        node[row.words[-1]] = row
    return tree


# A word leads to a Verb (a leaf) or to the words beneath it (a Verb
# Group). A run of keywords names a Verb or a Verb Group, never both.
_TREE = _build_tree()


def _call(wrapper: str, words: Sequence[str]) -> str:
    return " ".join([wrapper, *words])


def help_call(wrapper: str, words: Sequence[str]) -> str:
    """The invocation that prints the help page for `words`."""
    return " ".join([wrapper, "help", *words])


def _unknown_word(wrapper: str, level: Sequence[str], known: Iterable[str],
                  word: str) -> UsageError:
    """The one message for a word that names nothing, in a real
    invocation and in help alike: the level it was looked up under, and
    the known words close to it, or that level's help call when none is
    close."""
    message = f"`{_call(wrapper, level)}` has no word {word!r}"
    close = difflib.get_close_matches(word, list(known), n=3, cutoff=0.6)
    if close:
        return UsageError(f"{message}; close to it: {', '.join(close)}")
    return UsageError(message, help=help_call(wrapper, level))


def _checked(wrapper: str, words: Sequence[str]) -> None:
    """Refuse a caller's own mistake loudly: a Wrapper the table does not
    hold, or one string where a list of words belongs (which would be
    read letter by letter)."""
    if wrapper not in WRAPPERS:
        raise KeyError(f"not a Wrapper of the Verb grammar: {wrapper!r}")
    if isinstance(words, str):
        raise TypeError("the words of an invocation are a list, not a string")


def lookup(wrapper: str, words: Sequence[str]) -> Union[Verb, Group]:
    """What `words` name: a Verb, or a Verb Group (the root for no words).

    This is help's reading of its words. A Verb or Verb Group a Wrapper
    omits is still found, since help lists it with its reason (see
    omission()). Raises UsageError at the first word that names nothing.
    """
    _checked(wrapper, words)
    node = _TREE
    for position, word in enumerate(words):
        level = words[:position]
        if isinstance(node, Verb):
            raise _unknown_word(wrapper, level, (), word)
        if word not in node:
            raise _unknown_word(wrapper, level, node, word)
        node = node[word]
    if isinstance(node, Verb):
        return node
    return Group(tuple(words), tuple(node))


def walk(wrapper: str, argv: Sequence[str]) -> Tuple[Verb, List[str]]:
    """Read an invocation from the left: the Verb its leading words name,
    and the Wrapper Arguments after them, unparsed.

    `argv` is everything after the Wrapper's own name. Raises UsageError
    where the words name no Verb: a flag before the Verb, a word that
    names nothing, a Verb Group with nothing after it, or a Verb or Verb
    Group that `wrapper` omits.
    """
    _checked(wrapper, argv)
    node = _TREE
    taken: List[str] = []

    def omitted(what: Union[Verb, Group], noun: str) -> Optional[UsageError]:
        reason = omission(wrapper, what)
        if reason is None:
            return None
        return UsageError(f"{wrapper} has no `{what.name}`{noun}: {reason}",
                          help=help_call(wrapper, taken))

    for word in argv:
        if isinstance(node, Verb):
            break
        if word.startswith("-"):
            raise UsageError(
                f"no flag comes before the Verb: {word!r} is where a word "
                f"of the Verb's name goes",
                help=help_call(wrapper, taken),
            )
        if word not in node:
            raise _unknown_word(wrapper, taken, node, word)
        node = node[word]
        taken.append(word)
    if not isinstance(node, Verb):
        group = Group(tuple(taken), tuple(node))
        what = (f"`{_call(wrapper, taken)}` is a Verb Group, not a Verb"
                if taken else f"`{wrapper}` needs a Verb")
        raise (omitted(group, " Verbs")
               or UsageError(f"{what}: it runs nothing",
                             help=help_call(wrapper, taken)))
    refusal = omitted(node, "")
    if refusal is not None:
        raise refusal
    return node, list(argv[len(taken):])


def usage_error(wrapper: str, row: Verb, message: str) -> UsageError:
    """A refusal of a call to `row` on `wrapper`, carrying the Verb's
    usage line and its help call: the shape the parser's refusals have,
    for the ones a Verb makes itself (a value that is no token of the
    Tracker Schema, say)."""
    return UsageError(message, usage=row.usage(wrapper),
                      help=help_call(wrapper, row.words))


# ---------------------------------------------------------------------------
# Every Wrapper implements each row or omits it with a reason
# ---------------------------------------------------------------------------

def coverage_problems(wrapper: str, handled: Mapping[str, object],
                      unbuilt: Optional[Mapping[str, str]] = None) -> List[str]:
    """What keeps `wrapper` from covering the table, one line each; empty
    when every row is accounted for exactly once.

    handled -- the Verbs the Wrapper implements: a mapping from each
      Verb's name to the callable it runs. Names alone are refused
      (TypeError): they would say a Verb is implemented and show nothing
      that implements it.
    unbuilt -- the names of the Verbs it has not built yet, each with the
      ID of the Issue that builds it: how a Wrapper stays honest while it
      is built one change at a time.

    A row the Wrapper's platform cannot do is neither: the table holds
    that omission and its reason.
    """
    if not isinstance(handled, Mapping):
        raise TypeError(
            f"{wrapper}'s handlers are a mapping from a Verb's name to the "
            f"callable it runs, not {type(handled).__name__}")
    unbuilt = dict(unbuilt or {})
    problems: List[str] = []
    for name, handler in sorted(handled.items()):
        if not callable(handler):
            problems.append(f"{wrapper} implements `{name}` with "
                            f"something that cannot be called")
    handled = set(handled)
    for name in sorted((handled | set(unbuilt)) - set(_BY_NAME)):
        problems.append(f"{wrapper} names a Verb the table does not hold: "
                        f"`{name}`")
    for name in sorted(handled & set(unbuilt)):
        problems.append(f"{wrapper} both implements `{name}` and lists it "
                        f"as not built")
    for name, issue in sorted(unbuilt.items()):
        if not (isinstance(issue, str) and issue.strip()):
            problems.append(f"{wrapper} lists `{name}` as not built without "
                            f"the Issue that builds it")
    for row in VERBS:
        claimed = row.name in handled or row.name in unbuilt
        reason = omission(wrapper, row)
        if reason is not None and claimed:
            problems.append(f"{wrapper} claims `{row.name}`, which the table "
                            f"says it omits: {reason}")
        elif reason is None and not claimed:
            problems.append(f"{wrapper} neither implements `{row.name}` nor "
                            f"omits it with a reason")
    return problems


def declared(wrapper: str) -> Optional[Declared]:
    """What `wrapper` declares of itself, or None while it is not built on
    the grammar.

    A Wrapper built on the grammar names its handlers module in WRAPPERS.
    That module holds HANDLERS, and may hold UNBUILT and HELP: the three
    fields of Declared, in order.
    """
    module_name = WRAPPERS[wrapper].handlers
    if module_name is None:
        return None
    module = importlib.import_module(module_name)
    return Declared(module.HANDLERS, getattr(module, "UNBUILT", {}),
                    getattr(module, "HELP", {}))
