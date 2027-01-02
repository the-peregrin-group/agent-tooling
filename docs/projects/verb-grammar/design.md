# The Verb grammar: design

How the shared code holds the Wrappers to the Verb grammar, and why. The
grammar itself, every Verb and every rule, is the contract in
[proposal.md](proposal.md); what is built is in [index.md](index.md).

## Overview

Three modules under `cli/lib/` are the grammar in code. Every Wrapper built
on the grammar uses them, so none carries a copy that can drift:

| Module | What it is |
|---|---|
| `verbs.py` | The shared Verb table: one row per Verb, the tree of names the rows form, what `<where>` stands for on each Wrapper, and what each Wrapper omits |
| `tokens.py` | The token function: the one spelling of a Tracker Schema name in a command |
| `verb_arguments.py` | The argument parser: it tells a flag from a positional |

All three are data and pure functions. They read nothing, print nothing,
and never exit: a refusal is a `UsageError` whose text the Wrapper prints
before it exits 2. What stays each Wrapper's own is under
[What a Wrapper still does](#what-a-wrapper-still-does).

## The Verb table

`verbs.VERBS` holds every Verb of the grammar. A row is written as its
usage line, exactly as the proposal's tables write it, and carries:

- **its words**, the Wrapper Keywords that name it;
- **its positionals**, in order, each of one kind: where the Verb acts, a
  closed-set value, an Issue or comment ID, or a file;
- **its flags**, each with how its value is written, whether it repeats,
  and its choices where its set of values is closed;
- **its kind of act** (read, add, change, destroy), with a note where one
  call is graver (`issue link add` with a blocking type);
- **whether it has a twin.** The `issue any` twins are not written out:
  each is generated from its default Verb, with the same arguments, flags,
  and kind of act, so a twin cannot differ from its default Verb. A Verb
  that has a twin is one that checks the Issue is the caller's.

`verbs.WRAPPERS` holds the three Wrappers: the positionals `<where>`
stands for on each (the repo and the Forge identity on ghw and fjw,
nothing on bdw), and the module that holds its handlers once it is built
on the grammar.

**Omissions live in the table, not in the Wrapper.** A Verb a platform
cannot do, and a flag it cannot honour, are recorded with the reason a
caller is given. An omission is part of the grammar, agreed in the
proposal like a row, and a twin is omitted with its default Verb.

### The tree of names

The rows' words form the tree the grammar describes: a Verb is a leaf, and
a Verb Group is a run of words with Verbs beneath it. Building the tree
fails if a run of words would name both.

- `verbs.walk(wrapper, argv)` reads an invocation from the left and
  returns the Verb its leading words name and the arguments after them.
  It refuses a flag before the Verb, a word that names nothing, a Verb
  Group with nothing after it, and a Verb the Wrapper omits, which it
  refuses with the omission's reason.
- `verbs.lookup(wrapper, words)` is help's reading of its words: the Verb
  or Verb Group they name. It finds a Verb the Wrapper omits, since help
  lists it.

Both give one message for a word that names nothing: the level it was
looked up under, and the known words close to it, or that level's help
call when none is close.

## The token function

`tokens.token_of(name)` is the grammar's rule: the name in lowercase, each
run of characters other than ASCII letters, digits, `.`, `_`, `:`, and `/`
turned into one hyphen, and no hyphen left at either end.

`tokens.index(names)` indexes one closed set by token and finds the two
problems a set can have: names that share a token, and a name whose token
is empty. `tokens.name_for(value, index, what)` resolves the token a
caller gave to the name it stands for. It accepts the token and nothing
else, and its refusal names the token wherever the value given is a name,
or a near spelling of one, whose token is known. A token that two names
share names neither.

## The argument parser

`verb_arguments.parse(wrapper, verb, arguments)` takes what `walk` left
and returns each positional by its name in the usage line and each flag
given by its name. Its rule is the grammar's, stated for callers in the
[Argument contract](../../index.md#verbs-on-the-verb-grammar).

It settles shape only. Whether a value is a token the Tracker Schema
declares, an Issue that exists, or a file in a staging directory is the
Verb's to check, since only the Verb has the schema, the tracker, and the
path rules in hand.

## How it is kept true

Three checks, in `cli/lib/verbs_test.py` and
`cli/lib/verb_arguments_test.py`:

- **The table against the proposal.** A test reads the proposal's Verb
  tables and its list of twins and holds the rows to them: names, usage
  lines, kinds of act, order, and the flags of `issue list` and
  `issue create`. A Verb added to either without the other fails, which
  is how "a new Verb is agreed in the proposal first" is enforced.
- **The table against the grammar's rules.** No name is both a Verb and a
  Verb Group; positionals come in the one fixed order; none is optional
  but `help`'s words; only a file follows a list; a word that reads as a
  limit names a read.
- **Every Wrapper against the table.** `verbs.coverage_problems` accounts
  for every row exactly once: implemented, omitted by the table with a
  reason, or not built yet with the Issue that builds it. The parser is
  run against every row on every Wrapper.

### How a Wrapper joins

A Wrapper built on the grammar names its handlers module in its
`verbs.WRAPPERS` entry. That module holds:

- `HANDLERS`: a mapping from a Verb's name (`"issue close"`) to what the
  Wrapper runs for it;
- `UNBUILT`, optional: a mapping from the name of a Verb not built yet to
  the ID of the Issue that builds it.

From that change on, the coverage test fails for any row the Wrapper
neither implements, nor lists as unbuilt, nor omits through the table,
and for any Verb it claims that the table does not hold or says it omits.
`UNBUILT` lets a Wrapper be built one change at a time and stay honest;
an entry is a Known gap in the Wrapper's own project.

A Wrapper with no handlers module is skipped by that test, visibly. None
has one yet.

## What a Wrapper still does

- Prints a `UsageError` and exits 2, adding the skill to load.
- Renders help pages from the table, and writes each Verb's own help text.
- Validates each value: resolves tokens against the repo's Tracker
  Schema, checks the form of an Issue ID, holds files to the staging
  directories.
- Defines its platform's link types beside the shared `blocked-by`.
- Makes the check that an Issue is the caller's, on the Verbs the table
  marks (`checks_ownership`), and refuses the fallback Actor ID on the
  ones marked `refuses_fallback_actor`.

That the first two are done the same way on every Wrapper is owned by
`agent-tooling-u9n.32` (bdw, ghw, and fjw print usage errors and lay out
help the same way).

## Where the code had to choose

The proposal leaves these open, and the code settles them as follows.

- **Only ASCII letters are lowercased in a token.** Unicode lowercasing
  turns a few non-ASCII characters into ASCII letters (the Kelvin sign
  into `k`), so which names share a token would turn on the interpreter's
  Unicode tables. Any other character is outside the kept set and becomes
  a hyphen.
- **A positional that begins with `-` is refused**, not taken as a value.
  By the grammar only a token beginning with `--` starts the flags, so
  `-f` is a positional; but no Issue ID, token, repo, or word begins with
  `-`, a file that does is written `./-name`, and an agent that types a
  short flag is better told so than told its Issue does not exist.
- **A flag needs a value.** `--name` and `--name=` are refused: no flag
  of the grammar means anything empty.
- **Flags are read before positionals are counted.** A flag the Verb does
  not define, or one put among the positionals, is reported as that and
  not as the wrong count it causes.
- **A flag's value is checked only against a closed set.** Whether
  `--limit=0` or `--comments=0` means anything is the Verb's to say; the
  grammar gives no range.
- **fjw cannot honour `--parent=`.** The proposal omits fjw's
  `issue parent` Verbs because Forgejo has no sub-issues. The flag that
  sets or filters by a parent follows from that and is recorded as
  refused on fjw, on `issue create` and `issue list`.

## Rejected alternatives

- **`argparse`.** It accepts flags among the positionals, which the
  grammar forbids, as the hand-parsed Verbs found before it
  ([ghw design](../ghw/design.md)).
- **Each Wrapper declaring its own omissions.** A Wrapper could then drop
  a Verb without the grammar agreeing, and the reason a caller is given
  would be worded three ways.
- **Finding a Wrapper's handlers by a file-name convention, or through a
  test each Wrapper opts into.** Both fail open: a Wrapper that never
  created the file or the test would be held to nothing, silently. An
  entry in the table is one visible place.
- **Rows as structured literals.** A row written as the proposal's own
  usage line can be compared with the proposal by eye and by test; a
  literal of slots and kinds cannot.
- **Twins written out as rows.** Twenty-three rows that must each equal
  another are twenty-three chances to differ.
- **The parser validating values.** It has no schema, tracker, or path
  rules, and a half-check there would be repeated, differently, in each
  Verb.
