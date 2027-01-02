# The Verb grammar: design

How the shared code holds the Wrappers to the Verb grammar, and why. The
grammar itself, every Verb and every rule, is the contract in
[proposal.md](proposal.md); what is built is in [index.md](index.md).

## Overview

Five modules under `cli/lib/` are the grammar in code. Every Wrapper built
on the grammar uses them, so none carries a copy that can drift:

| Module | What it is |
|---|---|
| `verbs.py` | The shared Verb table: one row per Verb, the tree of names the rows form, and what differs by Wrapper (what `<where>` stands for, the link types, what is omitted, the skill its refusals name) |
| `tokens.py` | The token function: the one spelling of a Tracker Schema name in a command |
| `verb_arguments.py` | The argument parser: it tells a flag from a positional |
| `verb_help.py` | Help: it lays out each page from the table, around the Wrapper's own words |
| `verb_command.py` | The runner: it takes one invocation from its words to its exit code, and prints every refusal |

The first four are data and pure functions. They touch no tracker, file,
or network, print nothing, and never exit; the one thing they load is the
handlers module a Wrapper names (`verbs.declared`). Only the runner
prints. What stays each Wrapper's own is under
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
- **its steps**, where it is a compound Verb;
- **whether it has a twin.** The `issue any` twins are not written out:
  each is generated from its default Verb, with the same arguments, flags,
  kind of act, and steps, so a twin cannot differ from its default Verb. A
  Verb that has a twin is one that checks the Issue is the caller's.

What differs by Wrapper is in the same module:

- `verbs.WRAPPERS`: the positionals `<where>` stands for on each Wrapper
  (the repo and the Forge identity on ghw and fjw, nothing on bdw), the
  skill its refusals and help pages name, and the module that holds its
  handlers once it is built on the grammar.
- `verbs.LINK_TYPES`: the link types `issue link` takes on each Wrapper,
  so that a type two platforms share has one name on both.
- **Omissions.** A Verb a platform cannot do, and a flag it cannot honour,
  are recorded with the reason a caller is given. An omission is part of
  the grammar, agreed in the proposal like a row. A twin is omitted with
  its default Verb, and a Verb Group is omitted when every Verb beneath
  it is. No omitted flag is agreed yet.

### The tree of names

The rows' words form the tree the grammar describes: a Verb is a leaf, and
a Verb Group is a run of words with Verbs beneath it. Building the tree
fails if a run of words would name both.

- `verbs.walk(wrapper, argv)` reads an invocation from the left and
  returns the Verb its leading words name and the arguments after them.
  It refuses a flag before the Verb, a word that names nothing, and a
  Verb Group with nothing after it. A Verb the Wrapper omits, and a Verb
  Group it omits run alone, are refused with the omission's reason.
- `verbs.lookup(wrapper, words)` is help's reading of its words: the Verb
  or Verb Group they name. It finds what the Wrapper omits, since help
  lists it, and `verbs.omission` gives the reason for either.

Both give one message for a word that names nothing: the level it was
looked up under, and the known words close to it, or that level's help
call when none is close. A word a Wrapper omits is still a known word:
help lists it, and running it gives the reason. That holds beneath an
omitted Verb Group too, where the group's reason would mislead a caller
whose word the group never had.

A Wrapper that keeps commands of its own beside the grammar's while it is
rebuilt, as bdw does, looks at the first word itself before it calls
`walk`: the grammar's first words are `verbs.lookup(wrapper, []).children`.
`walk` has no answer that means "not mine".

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
share names neither. The same two functions serve a label as it is named
on the tracker, declared or not, which `issue label remove` needs.

## The argument parser

`verb_arguments.parse(wrapper, verb, arguments)` takes what `walk` left
and returns each positional by its name in the usage line and each flag
given by its name. Its rule is the grammar's, stated for callers in the
[Argument contract](../../index.md#verbs-on-the-verb-grammar).

It settles shape, and holds a value only to a closed set the table itself
defines: a flag's choices and a Wrapper's link types. Whether any other
value is a token the Tracker Schema declares, an Issue that exists, or a
file in a staging directory is the Verb's to check, since only the Verb
has the schema, the tracker, and the path rules in hand. A Verb raises
such a refusal through `Call.usage_error` (below), which gives it the
usage line and help call the parser's own refusals carry.

## Running an invocation

A Wrapper's command is one call, `verb_command.run(wrapper, argv)`, whose
result it exits with. A Wrapper that keeps commands of its own beside the
grammar's, and help for them, takes those out first. The runner walks the
words to a Verb, refuses one the Wrapper lists as not built yet, parses
the arguments, and calls the Wrapper's handler with a `Call`: the Verb's
row, and its positionals and flags by name. The handler returns an exit
code, or nothing when it did what it was asked. One handler can serve a
default Verb and its twin, since the row says whether to make the check.

Every usage error goes to stderr in one shape and exits 2:

```
error: no Close Reason has the token 'x'
usage: bdw issue close <close-reason> <issue> <reason-file>
help: bdw help issue close
Agents, load /use-bd immediately.
```

A handler makes one by raising `Call.usage_error`, and need not convert a
token that names nothing (`tokens.TokenError`) or a file outside the
staging directories (`staging.StagingPathError`): the runner does. It
validates a file with `staging.validate_staging_path`, which raises, and
not with the helpers there that print a refusal of their own and exit.

The usage line is there once a Verb was reached, and the help line
wherever the message does not already offer a close word. The last line
follows every ending that is not 0, whether the handler returned the code
or shared code exited with it, so a Verb cannot leave it out. A crash is a
traceback and exits 1, with no such line, since it is a defect and not a
refusal.

## Help pages

`verb_help.page(wrapper, words, declared)` lays out three kinds of page.
Each part below is left out where it has nothing to say, and each page
ends with the skill to load.

- **A Verb:** its usage line, the Wrapper's own words, its kind of act, a
  compound Verb's steps, whose Issue or comment it checks for and its
  twin, and what the usage line cannot say of its arguments: the token
  rule, the Wrapper's link types, where a file may be, and a flag the
  Wrapper refuses.
- **A Verb Group, or the Wrapper:** the Wrapper's own words, the usage
  line of every Verb beneath it, the Verbs not built yet with the Issue
  that builds each, and what the Wrapper omits with the reason, a Verb
  Group omitted whole listed once. The twins are listed on the pages
  within `issue any`, and the other pages point there, since a twin takes
  the same arguments.
- **What the Wrapper omits:** the reason, and the Wrapper's own words on
  what to do instead, if it has any.

A Verb that is not built yet has a page that says so, in words that cannot
be read as an omission.

## How it is kept true

Four checks, in `cli/lib/verbs_test.py`,
`cli/lib/verb_arguments_test.py`, and `cli/lib/verb_command_test.py`:

- **The table against the proposal.** A test reads the proposal and holds
  the table to it: the Verb tables (names, usage lines, kinds of act,
  order), the list of twins, every flag (whose it is, by the list item
  it is written in, its value where the proposal writes one, and whether
  it repeats), the compound Verbs and their steps, and the omissions and
  link types in "What differs by platform". A change to either without the
  other fails, which is how "a new Verb is agreed in the proposal first"
  is enforced.
- **The table against the grammar's rules.** No name is both a Verb and a
  Verb Group; positionals come in the one fixed order; none is optional
  but `help`'s words; only a file follows a list; a word that reads as a
  limit names a read.
- **Every Wrapper against the table.** `verbs.coverage_problems` accounts
  for every row exactly once: implemented by something callable, omitted
  by the table with a reason, or not built yet with the Issue that builds
  it. The parser is run against every row on every Wrapper.
- **Every Wrapper against the one form of errors and help.** The same
  mistake is made on each Wrapper and held to one text, and so are the
  pages. `verb_help.help_problems` fails a Wrapper that implements a Verb
  and has no words for it, and a Wrapper's `help` must be the shared one.

### How a Wrapper joins

A Wrapper built on the grammar names its handlers module in its
`verbs.WRAPPERS` entry. That module holds:

- `HANDLERS`: a mapping from a Verb's name (`"issue close"`) to the
  callable the Wrapper runs for it. For `help` that is
  `verb_command.print_help`;
- `UNBUILT`, optional: a mapping from the name of a Verb not built yet to
  the ID of the Issue that builds it;
- `HELP`: a mapping from the name of a Verb or Verb Group (`""` for the
  Wrapper itself) to the Wrapper's own words on that page. Every Verb it
  implements needs words, a twin excepted: a twin with none shows its
  default Verb's. The text may come from files shipped beside the Wrapper
  ([ADR 0022](../../adr/0022-platform-usage-lives-in-the-wrappers-help.md),
  platform usage lives in the Wrapper's help).

From that change on, the coverage test fails for any row the Wrapper
neither implements, nor lists as unbuilt, nor omits through the table,
and for any Verb it claims that the table does not hold or says it omits.
`UNBUILT` lets a Wrapper be built one change at a time and stay honest;
an entry is a Known gap in the Wrapper's own project.

Until a Wrapper joins, its coverage test is a visible skip, and the same
test fails if the Wrapper's command (`cli/<wrapper>`) imports the shared
table, itself or through a module it imports. So a Wrapper does not come
to run the grammar's Verbs without being held to the table. What that
check does and does not see:

- It follows `import` statements, wherever they are written, and fails
  loudly on an import of `lib` it cannot follow. It does not see a module
  loaded by name at run time (`importlib`, `runpy`, `exec`), one found
  through a path added to `sys.path` at run time, or a command that is
  not `cli/<wrapper>`.
- It fires on any path to the table. So shared code that imports the
  table lives in a module that only Wrappers on the grammar import, and
  not in one every Wrapper already uses (`lib/plan.py`, say), which
  would fail the test of a Wrapper that has not joined.

## What a Wrapper still does

- Writes the words of each help page that are its own, and the handler of
  each Verb.
- Validates each value: resolves tokens against the repo's Tracker
  Schema, checks the form of an Issue ID, holds files to the staging
  directories.
- Makes the check that an Issue is the caller's, on the Verbs the table
  marks (`checks_ownership`), and refuses the fallback Actor ID on the
  ones marked `refuses_fallback_actor`.

## Where the code had to choose

The proposal leaves these open, and the code settles them as follows.

- **Only ASCII letters are lowercased in a token, and a name is taken as
  written.** Unicode lowercasing turns a few non-ASCII characters into
  ASCII letters (the Kelvin sign into `k`), so which names share a token
  would turn on the interpreter's Unicode tables. Any other character is
  outside the kept set and becomes a hyphen. Nothing is normalised first,
  so an accented letter written as one character and the same letter
  written as a letter and a combining mark give different tokens.
- **No value begins with `-`.** By the grammar only a token beginning
  with `--` starts the flags, so `-f` is a positional; but no Issue ID,
  token, repo, or word begins with `-`, a file that does is written
  `./-name`, and an agent that types a short flag is better told so than
  told its Issue does not exist. A flag's value is held to the same rule
  (`--label=--force` is refused), so that no Verb hands a flag-shaped
  value to the tool beneath it.
- **A flag needs a value.** `--name` and `--name=` are refused: no flag
  of the grammar means anything empty.
- **Flags are read before positionals are counted.** A flag the Verb does
  not define, or one put among the positionals, is reported as that and
  not as the wrong count it causes.
- **A flag's value is otherwise checked only against a closed set.**
  Whether `--limit=0` or `--comments=0` means anything is the Verb's to
  say; the grammar gives no range.
- **ghw's link types are `blocked-by` alone.** The proposal adds
  `relates-to` once GitHub's own link of that name is confirmed, so the
  table does not hold it yet.
- **Every Verb has its own help page.** The grammar lets a Verb share the
  page above it. Since most of a page comes from the table, a page per
  Verb costs nothing, and a Wrapper that wants two Verbs to share words
  gives both the same text.
- **Each Wrapper's refusals name its platform skill** (`use-bd`,
  `use-github`, `use-forgejo`). The grammar says only "the skill to load".
  The platform skill is the one that says which issue skills apply
  ([ADR 0022](../../adr/0022-platform-usage-lives-in-the-wrappers-help.md)),
  so the line stays right as the issue skills change, and it is the line
  bdw prints already.

## Rejected alternatives

- **Errors and help as a convention each Wrapper follows.** Nothing would
  check that three copies still print the same text.
- **A Verb's handler printing its own refusals.** The shape would be each
  handler's to remember, and the skill line the first thing forgotten.
- **`argparse`.** It accepts flags among the positionals, which the
  grammar forbids, as the hand-parsed Verbs found before it
  ([ghw design](../ghw/design.md)).
- **Each Wrapper declaring its own omissions.** A Wrapper could then drop
  a Verb without the grammar agreeing, and the reason a caller is given
  would be worded three ways.
- **Finding a Wrapper's handlers by a file-name convention, or through a
  test each Wrapper opts into.** Both fail open: a Wrapper that never
  created the file or the test would be held to nothing, silently. An
  entry in the table is one visible place, and the check on what a
  Wrapper's command imports catches the entry left unset.
- **Rows as structured literals.** A row written as the proposal's own
  usage line can be compared with the proposal by eye and by test; a
  literal of slots and kinds cannot.
- **Twins written out as rows.** Twenty-three rows that must each equal
  another are twenty-three chances to differ.
- **The parser validating every value.** It has no schema, tracker, or
  path rules, and a half-check there would be repeated, differently, in
  each Verb.
- **An omitted flag recorded ahead of the proposal.** fjw's `--parent=`
  follows from Forgejo having no sub-issues, but an omission is the
  grammar's to agree, so the table holds none until the proposal does.
