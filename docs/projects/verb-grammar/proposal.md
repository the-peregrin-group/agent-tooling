---
status: wip
---

# The Verb grammar: proposal

This document captures state as of 2027-01-02. For current state, see
[index.md](index.md).

No Wrapper has built this grammar yet. While its status is `wip` this
proposal is revised in place, and its history is in git.

One grammar for the issue Verbs of every Wrapper. bdw (Beads), ghw (GitHub),
and fjw (Forgejo) spell the same operation the same way, so a skill names a
Verb once, a Permission rule is written once, and an agent that knows one
Wrapper knows the others. What each Wrapper has built of it is in
[index.md](index.md).

The grammar covers four top-level words: `help`, `orient`, the `issue` Verb
Group, and the `tracker` Verb Group. Pull request and git Verbs are outside
it until their own work joins them. The lexicon's rules for a Verb are
meant for every Wrapper's Verbs, those included.

## An invocation

Each Wrapper is one command. The words after it name the operation, and
the values after those say what to act on:

```
ghw issue close the-org/the-repo agent done 42 /tmp/claude/reason_42.md
└┬┘ └────┬────┘ └───────────────────────┬──────────────────────────────┘
Wrapper  Wrapper Keywords               Wrapper Arguments
```

- **Wrapper Keywords** are fixed words. Together they name one Verb
  (`issue close`), and they come first, in one unbroken run.
- **Wrapper Arguments** are everything after: values that say where, which
  Issue, which value, which file. They never change which Verb runs.

The names form a tree. A Verb is a leaf (`orient`, `issue close`,
`issue edit title`), so Verbs differ in how many words they take. A word
that has Verbs beneath it is a Verb Group (`issue`, `issue edit`). A run of
keywords names a Verb or a Verb Group, never both, and a Verb Group cannot
be run: `ghw issue` alone is a usage error that points to its help.

Two tests decide whether a word is a keyword or an argument:

- **Reading an invocation:** walk the tree from the left. Every word
  consumed on the way to a Verb is a keyword; everything after is an
  argument.
- **Designing a Verb:** a word is a keyword if it selects a different
  operation, one a project might grant separately or that has its own
  arguments or help. It is an argument if it parameterizes the same
  operation. A filter is an argument, so there is no alias Verb for a
  filtered list.

## The Verbs

`<where>` is where the Verb acts. On ghw and fjw it is `<repo> <identity>`:
the repo, then the Forge identity the call acts as. On bdw it is nothing:
the workspace is the current directory's `.beads/`, and the Actor comes
from the session.

"Kind of act" is what a Permission rule's author weighs: a read, an
addition, a change to what exists, or a destruction.

### Outside any Verb Group

| Verb | Usage | Kind of act |
|---|---|---|
| `help` | `help [<word>...]` | read |
| `orient` | `orient <where>` | read |

`orient` reports the repo's Tracker Schema, the tracker's live structure,
the link types the platform has, and the caller's Actor ID, so an agent
never guesses a label, a state, or a board field, and can tell its own
claims from another's.

### `issue`: reading

| Verb | Usage | Kind of act |
|---|---|---|
| `issue show` | `issue show <where> <issue>...` | read |
| `issue list` | `issue list <where> [filters]` | read |
| `issue search` | `issue search <where> <queries-file>` | read |

Every read prints one JSON document, with exact times.

- `issue show` returns each named Issue whole: title, Issue Kind, Issue
  Priority, Issue State, labels, parent and children, links, the claim
  (who holds it and since when), whether it waits on a person (who asked
  and why), the Close Reason and its reason on a closed Issue, the times
  it was created, updated, and closed, the description, and the comments,
  each with its ID. `--comments=<n>` keeps only the latest `n`.
- `issue list` is a complete enumeration by structured fields. A row holds
  what `issue show` returns except the description and the comments, so a
  pass over a tracker needs no `issue show` per Issue. Rows come in
  priority order. Every filter is a flag: `--state=` (repeatable),
  `--kind=`, `--priority=`, `--label=`, `--parent=`, `--close-reason=`,
  `--claimed=yes|no|mine`, `--human-input=yes|no`,
  `--closed=only|include` (open Issues only when absent; `--close-reason=`
  lists closed Issues without it), `--ready=yes`, and `--limit=`. A list
  cut short by `--limit=` says so and says how many rows it left out.
- **Ready work** is the same on every platform: an open Issue that nobody
  has claimed, that no open Issue blocks, that has no open children, and
  that does not wait on a person. It says nothing of Issue State: an
  Issue released into review is ready work for a reviewer, and not for
  whoever builds. An agent's queue is ready work in the states it works,
  `--ready=yes` with `--state=`.
- `issue search` is a ranked, best-effort text match. Its file holds one
  query per line, up to a cap the Wrapper's help states; one call runs
  every line and returns one de-duplicated, bounded result that says when
  it was cut. Each hit shows the lines that matched it, whether the Issue
  is open, and its Close Reason. A line is plain words: the Wrapper
  refuses one that carries the platform's search operators, which could
  reach outside `<where>` or override the search's own bounds. On every
  platform it covers titles and descriptions, open and closed. Where the
  platform's own search falls short of that, the Wrapper matches in code,
  so an agent never reads a whole tracker into its context to search it.
  Comments are searched only where the platform's search covers them.

### `issue`: writing

Every usage line below begins with the Wrapper and ends as shown. A file
argument is a path in a staging directory.

| Verb | Usage | Kind of act |
|---|---|---|
| `issue create` | `issue create <where> <kind> <priority> <state> <issue-file>` | add |
| `issue comment add` | `issue comment add <where> <issue> <comment-file>` | add |
| `issue comment edit` | `issue comment edit <where> <issue> <comment> <comment-file>` | change |
| `issue comment delete` | `issue comment delete <where> <issue> <comment>` | destroy |
| `issue claim` | `issue claim <where> <state> <issue>` | change |
| `issue release` | `issue release <where> <state> <issue> <note-file>` | change |
| `issue edit title` | `issue edit title <where> <issue> <title-file>` | change |
| `issue edit body` | `issue edit body <where> <issue> <body-file>` | change |
| `issue edit kind` | `issue edit kind <where> <kind> <issue>` | change |
| `issue edit priority` | `issue edit priority <where> <priority> <issue>` | change |
| `issue label add` | `issue label add <where> <label> <issue>` | add |
| `issue label remove` | `issue label remove <where> <label> <issue>` | change |
| `issue link add` | `issue link add <where> <link-type> <issue> <other-issue>` | add; change for a blocking type |
| `issue link remove` | `issue link remove <where> <link-type> <issue> <other-issue>` | change |
| `issue parent set` | `issue parent set <where> <issue> <parent>` | change |
| `issue parent clear` | `issue parent clear <where> <issue>` | change |
| `issue parent create` | `issue parent create <where> <kind> <priority> <state> <issue>... <issue-file>` | change |
| `issue move` | `issue move <where> <state> <issue> <note-file>` | change |
| `issue close` | `issue close <where> <close-reason> <issue> <reason-file>` | change |
| `issue reopen` | `issue reopen <where> <state> <issue> <reason-file>` | change |
| `issue duplicate` | `issue duplicate <where> <issue> <canonical> <reason-file>` | change |
| `issue supersede` | `issue supersede <where> <issue> <successor> <reason-file>` | change |
| `issue merge` | `issue merge <where> <survivor> <other>... <body-file>` | destroy |
| `issue human-input request` | `issue human-input request <where> <state> <issue> <note-file>` | change |
| `issue human-input clear` | `issue human-input clear <where> <issue>` | change |
| `issue delete` | `issue delete <where> <issue>` | destroy |

What each write carries:

- **`issue create`** takes one file laid out like a commit message: the
  title on the first line, a blank line, then the description. The Wrapper
  refuses a file whose second line is not blank, or whose first line is
  empty or starts with `#`. The Issue Kind, Issue Priority, and Issue State
  are required positionals, so no Issue is filed without all three; the
  state is an open one. Flags: `--label=` (repeatable; the Wrapper refuses
  a filing that lacks a label the Tracker Schema requires of every Issue),
  `--parent=`, and `--blocked-by=` (repeatable), so that an Issue which
  must wait is never ready work between two calls. It prints the new
  Issue's ID.
- **`issue comment`** adds to the Issue's log. `edit` and `delete` exist so
  that a project can grant them case by case; the skills still treat
  comments as append-only. `<comment>` is the comment's ID as `issue show`
  prints it. Both refuse a comment that a Wrapper wrote for another Verb
  (a claim, a release or move note, a close reason, a request for a
  person's input, a link), which would otherwise be a second way to undo
  that Verb.
- **`issue claim`** makes it visible that the caller is working the Issue,
  and names the Issue State the Issue is worked in. Picking up a Leaf
  Issue to build it is a claim into the state that means work is under
  way. A claim happens at any stage, so one that moves nothing, a Branch
  Issue pass say, names the current state. A claim and a release are the
  two ends of holding an Issue, and each says where the Issue sits.
- **`issue release`** gives the claim up and names the Issue State the
  Issue is left in, with a note that says why the work stopped or what it
  waits on. Where the work stands is the description's pick-up note, which
  `issue edit body` rewrites; the release note is the log entry beside it.
  Handing work to review is a release into the review state; stopping
  unfinished is a release into the state the work returns to; a release
  that moves nothing names the current state. The grammar has no review
  Verb because it names no Issue State: a repo's Tracker Schema may not
  have one.
- **`issue edit`** has one Verb per field. `title` takes a file holding the
  title on one line, and `body` a file holding the description only.
- **`issue label add`** takes a label the Issue Label Schema declares.
  **`issue label remove`** takes any label the Issue carries, so that an
  undeclared one can be taken off. Both refuse a Stand-in Label (a kind, a
  priority, an open state, a Close Reason, the mark that an Issue waits on
  a person), which changes only through the Verb for what it records.
- **`issue link`** reads as a sentence: `<issue>` is `<link-type>`
  `<other-issue>`. `blocked-by` is the shared link type; a Wrapper adds the
  types its platform has. A blocking link takes an Issue out of ready
  work, and the link type comes before the Issues so that a rule can
  grant the other types and hold that one back. `remove` removes only a
  link of the type named.
- **`issue parent`** is apart from the other links, so one rule covers
  every Verb that changes what an Issue sits under. `create` files a new
  parent and puts the named Issues under it in one call, and takes the
  flags `issue create` takes.
- **`issue move`** takes the state's token, never a label or a board
  option, with a note that says why.
- **`issue close`** takes the Close Reason and a file with the reason in
  words. It refuses the duplicate and superseded Close Reasons and points
  to `issue duplicate` and `issue supersede`, so no Issue is closed as a
  duplicate without a link to the one it duplicates. On an Issue that is
  already closed with no Close Reason recorded (closed by a merged pull
  request, or by hand), it records the Close Reason and the reason; where
  one is recorded, it changes nothing.
- **`issue duplicate`, `issue supersede`, and `issue merge`** close with
  the Close Reasons whose tokens are `duplicate` and `superseded`, which
  the default Tracker Schema declares. A Tracker Schema is its repo
  owner's, and may declare neither. Where it lacks the one a Verb needs,
  the Verb refuses and names the Close Reason that is missing, and
  `issue close` refuses the two only where the schema declares them.
- **`issue merge`** takes the survivor's new description. Each other Issue
  is closed with the duplicate Close Reason, a link to the survivor, and a
  reason the Wrapper writes that names it.
- **`issue reopen`** names the Issue State the Issue returns to, since a
  closed Issue holds no open state, and carries its reason.
- **`issue human-input request`** marks the Issue as waiting on a person,
  records who and why from the note, releases the caller's claim if the
  caller holds one, and leaves the Issue in the Issue State named, as
  `issue release` does. The Wrapper cannot choose that state: which one an
  Issue waits in is the repo's Issue State Diagram's to say. A caller that
  holds no claim names the Issue's current state to leave it where it is.
  The Verb never releases another Actor's claim. The mark is a Stand-in
  Label named `human` on every platform, which the Wrapper creates where
  it is missing, and ready work leaves a marked Issue out. `clear` removes
  the mark: the session that takes the work up again claims the Issue,
  then clears it.
- **`issue delete`** removes the Issue and its record. The skills close an
  Issue instead; the Verb exists so that a project can grant it case by
  case.

Compound Verbs (`issue parent create`, `issue duplicate`,
`issue supersede`, `issue merge`, `issue human-input request`) are covered
under [Compound Verbs](#compound-verbs).

### `issue any`: acting on any Issue

A Verb that changes an Issue acts only on an Issue that is the caller's:
one the caller holds the claim on, or one the caller filed that nobody
else has claimed. The `issue any` Verb Group holds a twin of each such
Verb, with the same arguments, that makes no such check:

`issue any close`, `issue any reopen`, `issue any delete`,
`issue any edit title|body|kind|priority`, `issue any label add|remove`,
`issue any link add|remove`, `issue any parent set|clear|create`,
`issue any move`, `issue any human-input request|clear`,
`issue any duplicate`, `issue any supersede`, `issue any merge`,
`issue any release`, and `issue any comment edit|delete`.

A default Verb, below, is an `issue` Verb outside the `issue any` Verb
Group, whether or not it has a twin. The ones that have a twin are the
ones that make the check.

- **A twin is its default Verb without the check.** It acts on any Issue:
  the caller's own, one nobody has claimed, and one another Actor has
  claimed. So a caller allowed a twin need not know whose Issue it is.
- **A twin warns when another Actor holds the claim, and does not
  refuse.** It prints who holds it. Changing work that someone holds
  takes judgement and a word to the holder, as editing a file another
  session is working in does. That discipline is the skills' to state and
  not the Wrapper's to enforce. A description rewritten under a claim may
  be overwritten by the holder's next rewrite.
- **`issue release` gives up only the caller's own claim.** Having filed
  the Issue is not enough. `issue any release` removes another Actor's
  claim, a forgotten one say. Taking over a claim is that, then
  `issue claim`.
- **A default Verb that names several Issues checks each one whose
  situation changes:** the Issue a link is added to or removed from (the
  first named), the child that `issue parent set` or `clear` moves, each
  Issue that `issue parent create` puts under the new parent, and every
  Issue that `issue merge` touches.
- **Putting an Issue under a parent never checks the parent.**
  `issue parent set` checks the child, and `issue create --parent=` checks
  nothing, so whoever finds new work files it where it belongs, under an
  Issue another Actor has claimed included. The Wrapper warns when another
  Actor holds the parent's claim. The cost is that a default Verb can take
  someone else's Issue out of ready work, or make a Leaf Issue a Branch
  Issue; whoever holds it can move the child out.
- **Holding the claim on a Branch Issue does not make its children the
  caller's.** A pass changes a child it did not file with a twin. So a
  pass allowed only the default Verbs can add children, and cannot
  rewrite, close, or move the ones an earlier session filed. That is the
  skills' own grading: adding children is routine, and removing or
  redrawing them may be denied or asked.
- **The comment twins are about whose comment it is.** `issue comment
  edit` and `delete` act on a comment the caller wrote, and their twins
  on anyone's.

No check and no twin: the reads, `issue create`, `issue comment add`, and
`issue claim`.

The split gives a project two grades: the default Verbs, and `issue any`.
One rule on `issue any` grants all 23 twins with nothing pinned: on a
forge, `<where>` comes after a Verb's words, so the rule reaches every
repo under every Forge identity. A rule that pins the repo and the
identity, or a value such as a Close Reason, is written per twin, 23 at
most. So is a finer grade, such as a triage run that may relabel and
reprioritize and may not close, delete, or merge. No rule can say "every
Issue but the ones someone holds": that is judgement. A deny or a prompt
on a default Verb that has a twin holds only with the same on the twin,
since the twin also acts on the caller's own Issue.

The Wrapper works out whose Issue it is from the caller's Actor ID, which
it derives from the session's environment and is never told. On a forge it
compares that with the Actor ID markers the Wrappers write. Every write a
forge Wrapper makes carries the marker
([ADR 0018](../../adr/0018-every-forge-operation-names-its-forge-identity.md),
every forge operation names its Forge identity). The check reads it on
claims, on filings, and on comments, which is how `issue comment edit`
and `delete` tell a comment the caller wrote, and one a Wrapper wrote for
another Verb. How a write that carries no text (a label, a link, a board
field) bears the marker is one decision for both forge Wrappers
(`agent-tooling-u9n.28`, decide how a forge write with no text carries the
Actor ID).

A Verb that makes the check refuses when the session has only the
fallback Actor ID that sessions share, and so does `issue claim`: each
turns on whose Issue it is, and that ID cannot say. The reads,
`issue create`, `issue comment add`, and the `issue any` Verbs still
run, so work found along the way can still be filed. Under that ID an
`issue any` Verb takes every claim to be another Actor's: it warns
whenever the Issue is claimed, and `issue any human-input request`
releases no claim. The Wrappers serve work done with an agent, so a
session with no identity of its own is a fault in its environment, and
the refusal makes the fault visible. Its message says to report the
fault. It does not point to `issue any`, and an Actor ID is never
supplied by hand.

The check guards against mistakes and is not a security boundary:
sub-agents share their session's Actor ID, a marker on a forge is text,
and "filed by the caller" holds only within the session that filed.

### `tracker`: the tracker's structure

| Verb | Usage | Kind of act |
|---|---|---|
| `tracker plan` | `tracker plan <where>` | read |
| `tracker apply` | `tracker apply <where>` | change |
| `tracker prune` | `tracker prune <where>` | destroy |

- `tracker plan` reports every difference between the live tracker and the
  repo's Tracker Schema.
- `tracker apply` makes the changes that remove nothing: missing labels,
  Stand-in Labels, board, fields, and options, and the colours,
  descriptions, and order of the ones that exist.
- `tracker prune` makes the destructive ones: it deletes undeclared labels
  and removes undeclared options after moving their Issues.

One group serves labels and board alike, so an agent need not know which
of them a platform has. Each Wrapper applies the schema to what its
platform has. What a platform's structure needs said beyond `<where>`
(which board, whether to create one, where the Issues of a removed option
go) is defined here when the Wrapper that needs it is scoped, in a form
the rules below allow. A choice that names where a Verb writes, that adds
a step, or that a Permission rule might pin is a required positional or a
Verb of its own, and never a flag. ghw's scoping has proposed its answers
([Proposed changes](#proposed-changes-not-yet-ratified)).

## Arguments and flags

1. **A required argument is positional, in one fixed order:** where the
   Verb acts; values from a closed set (Close Reason, link type, Issue
   State, Issue Kind, Issue Priority, label); the Issue ID or IDs; file
   paths. No positional is optional. `help` is the one exception: its words
   are a tail of any length.
2. **An optional argument is a flag,** written `--name=value` as one
   token, after every positional. Everything before the first token that
   begins with `--` is a positional, and everything from it on must be a
   flag the Verb defines. On a Verb that takes a list of Issues and then
   a file (`issue parent create`, `issue merge`), the file is the last
   positional and the Issues are the ones before it, so a flag never ends
   the list early. A file whose name begins with `-` is written
   `./-name`.
3. **Nothing a Permission rule might need to pin is a flag,** since a
   prefix rule cannot reach one. That is why the Issue State is a
   positional on `issue create`.
4. **Nothing does more than the words before it promise.** Reading a
   command left to right, each word and each argument stays within what
   the words to its left say. So the prefix a Permission rule grants is an
   honest ceiling on what it allows.
   - A noun (`issue`, `comment`, `label`, `tracker`) promises nothing, so
     Verbs of any risk may sit beneath it.
   - A word that reads as a limit (`show`, `list`, `search`, `plan`) binds
     everything after it.
   - An argument chooses which Issue or which value. It never turns a read
     into a write, adds a side effect, widens the target, skips a check, or
     names something to run or somewhere to write. There is no force flag.
   - Something riskier gets a different prefix: `issue any close` beside
     `issue close`, `tracker apply` beside `tracker plan`.

**Free text travels in files.** No Verb, read or write, takes a title, a
description, a comment, a reason, or a query inline. A harness can refuse
inline text for reasons that have nothing to do with the Wrapper, and a
deny rule can match a word inside it.

**Closed-set values are the Tracker Schema's words, as tokens.** An agent
names an Issue State, Issue Kind, Issue Priority, Close Reason, or label
by the token of the name the repo's Tracker Schema declares: the name in
lowercase, with each run of characters other than ASCII letters, digits,
`.`, `_`, `:`, and `/` turned into one hyphen, and no hyphen left at
either end. `In review` is `in-review`, `Needs Eng Design` is
`needs-eng-design`, `P1` is `p1`, and `area:wrappers` is itself. A token
therefore holds nothing a shell treats specially. A Wrapper accepts the
token and nothing else, and its refusal names the token. So each value
has exactly one spelling in a command, and a Permission rule can pin it;
a name with a space in it has three, one for each way a shell can quote
it, and a Wrapper cannot tell them apart. `orient` lists each value's
token beside its name. Help states the rule and points to `orient`: it
takes no `<where>`, so it cannot read a repo's Tracker Schema. Two names
with one token, and a name whose token would be empty, are problems in
the Tracker Schema.

`issue label remove` also takes a label the Tracker Schema does not
declare. It is named by the token of its name on the tracker, by the same
rule, and where two labels the Issue carries share a token the Verb
refuses and names both. A label whose token would be empty cannot be
named to the Verb, and is left to the platform's own tools.

A `<state>` argument names an open Issue State: the only way to the
closed state is a Verb that closes, which also ends the caller's claim.
The Wrapper translates a token to whatever the platform holds: a field,
a board option, or a Stand-in Label
([use-issues design](../use-issues/design.md#where-an-issue-state-is-recorded)).

**No flag comes before the Verb.** `ghw --json issue list` is a usage
error, since a prefix rule starts at the Wrapper Keywords.

The general rule that a Wrapper refuses what its usage line does not define
is the [Argument contract](../../index.md#argument-contract). It states
the rule above for the Verbs of this grammar, which parse with one shared
parser ([Keeping it true](#keeping-it-true)), beside the rule of the Verbs
shipped before it, which parse their own arguments: there a required slot
takes a flag-shaped token as its value, and a tail refuses one.

## Compound Verbs

A procedure made of other Verbs' steps gets a Verb of its own. Code is
faster, cheaper, and more certain than an agent stepping through calls, and
what it reads and writes between the steps never enters the agent's
context. The simple Verbs stay beside the compound ones.

| Verb | Steps, in order |
|---|---|
| `issue parent create` | file the parent; put each named Issue under it |
| `issue duplicate` | link the Issue to the canonical one; close it with the duplicate Close Reason |
| `issue supersede` | link the Issue to its successor; close it with the superseded Close Reason |
| `issue merge` | rewrite the survivor's description from the file; close each other Issue, pointing to the survivor |
| `issue human-input request` | mark the Issue; record who and why; release the caller's claim, if it holds one; leave the Issue in the state named |

Every compound Verb names its steps in its help, is safe to run again after
a partial failure, reports which steps landed, and is to be granted as its
strictest step would be. Safe to run again is the Wrapper's work, not the
platform's gift: it looks for what an earlier run left before it repeats a
step. Where a compound Verb fits, a skill names it and not its steps.

A Verb that splits one Issue into several is proposed and not yet in the
grammar (`agent-tooling-yi0j`, add a split Verb with the manifest format
it needs).

## Help and errors

- **Help is `<wrapper> help <words>`,** granted by one rule per Wrapper
  (`Bash(ghw help *)`). It answers at the deepest level of the words for
  which a page exists: `ghw help` for the Wrapper, `ghw help issue` for the
  Verb Group, `ghw help issue close` for the Verb. No depth is fixed;
  whether a deeper Verb has its own page or shares the page above it is
  decided by what serves the reader.
- **A word help does not know** exits 2 and prints no page. The message
  names the level the word was looked up under and offers the known words
  close to it, or that level's help call when none is close. A mistyped
  word in a real invocation gets the same message. A Wrapper never runs
  its own suggestion.
- **`--help` after a Verb** is a usage error that points to
  `<wrapper> help <words>`. Otherwise help would be granted by the Verb's
  own rule, or denied with it.
- **A Verb the platform omits** exits 2 with the reason and the skill to
  load. Help lists it with that reason, and lists an omitted Verb Group
  once, in a section of its own.
- **Exit codes** follow the
  [Exit-code contract](../../index.md#exit-code-contract), and every
  refusal names the skill to load.
- **The refusals this grammar adds exit 2,** since in each the caller has
  something to change. A Verb that makes the ownership check, on an
  Issue that is not the caller's: claim it first, or use the `issue any`
  Verb, and the message names both. A Verb that needs a Close Reason the
  Tracker Schema does not declare: close with one it does. A Verb that
  makes the check, or `issue claim`, under the fallback Actor ID: the
  session's environment is what has to change, and the message says to
  report it.

## How a Wrapper may differ

The goal is that a Verb is spelled and behaves the same on every platform.
A Wrapper departs from the shared form only where its platform makes that
form functionally impossible, and its help says so.

Fixed everywhere: the Verb names, the rules on arguments and flags, the
help form, the exit codes, and the words for closed-set values.

The departures known today:

- **Where it acts.** ghw and fjw take the repo and the Forge identity; bdw
  takes neither.
- **The form of an Issue ID.**
- **The values of a closed set the platform owns,** such as link types.
  A value that two platforms share has one name on both.
- **A Verb the platform cannot do,** which its Wrapper omits.

There is no platform-only Verb. A Verb that matters to one platform joins
the grammar, and the other Wrappers omit it with a reason. A flag or a
closed-set value follows the same rule: it is defined once, and a Wrapper
whose platform cannot honour it refuses it with a reason and never ignores
it.

A Wrapper has a Verb for every operation in the core workflow that work
done with an agent needs, however risky, whether the agent works alone or
with a person. A person working without an agent does not need the
Wrappers. Which operations are core is decided in this proposal, and none
is left out because it should be attended-only:
Permission rules decide who may run each. So a Wrapper lacks a Verb for two
reasons only: its platform cannot do the operation, or the operation is
outside the core workflow. bdw offers Verbs only and passes none of bd's
own commands through.

### What differs by platform

One name does not mean one guarantee. Each Verb's help states what it
guarantees on its platform; the differences that matter are here.

| Verb | bdw (Beads) | ghw (GitHub) | fjw (Forgejo) |
|---|---|---|---|
| `issue claim` | Beads' own claim: atomic, and refused when another Actor holds it. A repeat by the same Actor succeeds, and the claim carries a lease that no Verb renews yet. The state named is set in its Stand-in Label, in a second write | a comment carrying the Actor ID: not atomic, and listing claims costs a read per Issue | as ghw |
| `issue release` | clears the claim, which returns Beads' status to open, and sets the Stand-in Label of the state named | removes the claim and moves the Issue | as ghw |
| `issue move` | the state's Stand-in Label | the board's `Status` field, or the state's Stand-in Label where no board is linked | the state's Stand-in Label, on an exclusive scope where the server has one: a second label replaces the first |
| `issue comment edit`, `delete` | omitted: comments are add-only | present | present; a comment's ID is unique across the repo |
| `issue parent` Verbs | Beads' parent and child | sub-issues | omitted: no sub-issues |
| `issue link` types | `blocked-by`, `relates-to`, `discovered-from`, chosen from the types Beads has | `blocked-by`, and `relates-to` once GitHub's own link of that name is confirmed | `blocked-by` |
| `issue duplicate`, `supersede` | Beads' own duplicate and supersede links, with the reason in the Issue's log, since Beads' commands take none | duplicate: GitHub's own duplicate link and close reason; supersede: a comment naming the successor, and GitHub's nearest close reason | a comment naming the other Issue |
| `issue search` | Beads' own query over titles and descriptions | GitHub's search, whose rate limit sets the cap on lines | Forgejo's search, which also covers comments |
| `issue close` | the Close Reason's Stand-in Label, and the reason text in Beads' own close reason | the Stand-in Label, GitHub's nearest close reason, and `Closed` on a linked board | the Stand-in Label; refused while an open Issue blocks this one, as Forgejo itself refuses it, and so are `issue duplicate`, `supersede`, and `merge` |
| `issue delete` | Beads' delete, which also rewrites the mentions of the Issue in the Issues linked to it | needs rights that an agent's Forge identity may not have | as ghw, and refuses an ID that names a pull request |
| `tracker` Verbs | the Issue Kinds Beads must be told of; Beads has no list of labels apart from the ones in use, and its priorities are fixed | labels and the linked board | labels, which Forgejo shares with pull requests; there is no board |

The cells are from the [2026-12-31 paper checks](2026-12-31-paper-checks.md),
which also say what each check could not verify. The bdw cells for
`issue claim`, `issue release`, and `issue move` were changed after them;
the checks' addendum says what was walked again.

On Beads an open Issue State is a Stand-in Label because Beads' status
cannot hold it. A claim sets the status to `in_progress`, and a release or
a reopen sets it to `open`, whatever it was before. That is Beads 1.3.0's
behaviour, and it is unchanged upstream as of 1.5.1. So Beads' status says
only claimed, unclaimed, or closed, and on bdw:

- a Verb that names a state makes two writes, the platform's own and the
  label;
- `issue list` filters by state itself, and leaves a waiting Issue out
  of ready work itself, since Beads' own ready query knows neither the
  state label nor the waiting mark;
- an Issue filed under a parent needs its own state label set and any
  label it inherited from the parent removed, if Beads copies a parent's
  labels to a new child as reported upstream (to confirm when bdw is
  scoped).

## Names that needed judgement

Rule 4 asks that a name promise as much as its Verb does. Whether one does
is judged when the Verb is named, and these are the cases that were not
obvious:

- **`issue parent create`.** Its last word reads as an addition, though
  the Verb changes what existing Issues sit under. It passes because
  `issue parent` already says that parentage changes.
- **`issue claim` and `issue release`.** Each also moves the Issue to the
  state named. They pass because the state is a required positional, so
  the move is visible in the call and a rule can pin it. It follows that
  a rule withholding `issue move` does not keep an agent from changing an
  Issue's state: a project that pins states pins them on `issue claim`,
  `issue release`, `issue reopen`, and `issue human-input request` as
  well.
- **`issue human-input request`.** It also releases the caller's claim
  and leaves the Issue in the state named. It passes because the state
  is a required positional, as for a claim and a release, and giving up
  one's own claim is no riskier than the mark.
- **`issue duplicate` and `issue supersede`.** Each closes an Issue. They
  pass because each name is the Close Reason it closes with.
- **`issue merge`.** It closes Issues and rewrites the survivor's
  description, so it is granted as a destruction.

## Keeping it true

One shared table of Verbs lives in code, with a test that every Wrapper
implements each row or omits it with a reason. A new Verb is a new row,
agreed in this document first: a second test holds the table to this
document (the Verb tables, the twins, the flags, the compound Verbs, and
the omissions and link types in "What differs by platform"), so a change
to either without the other fails. One shared function turns a Tracker
Schema name into its token, and one shared parser tells a flag from a
positional. The [design](design.md) says where each lives and how a
Wrapper joins.

## Proposed changes, not yet ratified

Scoping ghw found that the grammar above needs the changes below
([ghw's proposal](../ghw/issue-verbs-proposal.md#changes-to-the-grammar)
argues each). None is ratified, and none is made in the text above or in
the shared Verb table. Once the maintainer has ruled on them,
`agent-tooling-u9n.36` (the grammar and the shared Verb table take the
changes ghw's scoping proposed) folds the ratified ones into this
document and the table in one change, and this section goes.

The `tracker` group:

- **A Verb that creates the project board.** Its keywords are
  `tracker board create` and it takes `<where>` alone. It creates the
  board the Tracker Schema asks for on a repo that has none, links it,
  and carries each Issue's state and priority onto it. It is graded a
  change, and it is a Verb of its own because it changes where the repo
  records state and priority, which an owner chooses. bdw and fjw omit
  it: neither platform has a board. It joins "Names that needed
  judgement": its last word reads as an addition, though the Verb moves
  where existing Issues' values are recorded. It passes because it sits
  in the group that changes the tracker's structure, and it removes
  nothing.
- **`tracker apply` never creates a board.** Today's text lists the
  board among what it adds. On a repo that has a linked board it still
  adds missing fields and options, and it carries onto the board any
  state or priority that an Issue still holds only in a Stand-in Label.
- **`tracker plan` takes a flag naming the branch to read the Tracker
  Schema from,** `--schema-ref=<branch>`, so an owner sees what a change
  to the schema would do before merging it. `tracker apply` and
  `tracker prune` take no such flag. Whether bdw honours or refuses it
  is for bdw's scoping to say.
- **`tracker prune` no longer moves open Issues.** Today's text has it
  remove undeclared options "after moving their Issues". Proposed: a
  closed Issue on a removed option moves to the closed state, and the
  Verb refuses (exit `2`) while any other item holds the option (an open
  Issue, a draft, or a pull request), naming each, so that a person or
  an agent moves an Issue with `issue any move` or
  `issue any edit priority` and judges the move.
- **`tracker prune` deletes two more kinds of Stand-in Label:** the ones
  a board has taken over from, once every Issue that carries one has its
  value on the board, and the ones for values the Tracker Schema no
  longer declares, once no Issue carries one.
- **The fields on a board that the Tracker Schema does not describe:**
  on ghw, the Wrapper's own `Size` and `Last Triaged` stay and no Verb
  writes them, and any other is left alone and listed by `tracker plan`.
- **Which board** is the one board linked to the repo. With several
  linked, a Verb that needs the board refuses (exit `2`), and no
  argument chooses.

The reads:

- **`issue show` and `issue list` rows gain two fields:** the Issue's
  assignees, and a list of problems, which is empty unless the tracker
  holds the Issue in a way the Tracker Schema does not allow (two state
  labels, closed with no Close Reason, and the like).

Stand-in Labels:

- **One derivation of a Stand-in Label's name for every Wrapper,** in
  shared code beside the token function: what the label records, a
  colon, and the value's token (`state:needs-triage`,
  `close-reason:duplicate`, `kind:bug`, `priority:p1`). bdw's scoping
  proposed the first two for Beads and asked whether the forges want
  the same; ghw does.

The ghw cells of "What differs by platform", from a read-only check of
GitHub's live API on 2027-01-01:

- **`issue claim`:** not atomic, so the Wrapper reads again after
  posting and the earliest claim stands; a claim never expires; listing
  claims reads each Issue's latest comments in the request that lists
  it, and costs no read per Issue in the ordinary case.
- **`issue release`:** a comment that ends the claim, which stays in
  the log, and a move of the Issue.
- **`issue link` types:** `blocked-by` and `relates-to`, both GitHub's
  own links. `relates-to` is confirmed.
- **`issue search`:** GitHub's search through GraphQL, which also
  covers comments and runs every line in one request, so the rate limit
  no longer sets the cap on lines.
- **`tracker` Verbs:** labels and the one linked board, with the Verb
  above that creates it.

fjw's cells for `issue claim` and `issue release` read "as ghw". What
they become is for fjw's scoping to say (`agent-tooling-u9n.25`).

## Alternatives ruled out

- **One executable per Verb** (`ghw-issue-close`). A help form cannot be
  granted once for the whole Wrapper, and each Wrapper's Verbs had their
  own argument shapes.
- **A dispatcher that forwards to the platform's own tool.** It keeps the
  platform's grammar, which is what makes one spelling impossible.
- **Leaving risky Verbs out** (delete, removing another's claim, editing a
  comment). An absent Verb cannot be approved case by case, so the work
  falls back to the raw tool or to a person.
- **A force flag, or a write as a mode of a read Verb.** A rule that
  allows the safe form would allow the unsafe one.
- **Platform-only Verbs.** Each one is a place where knowing one Wrapper
  no longer tells an agent about the others.
- **A Verb per situation as a token on a shared Verb.** A fixed word that
  selects a different operation is part of the Verb's name; the tree needs
  no second notion.
- **Composing procedures from simple Verbs in the skills.** It costs calls
  and context, and nothing guarantees the steps are all taken.
- **A waiting Verb named `wait`, or a pair named `human-review`.** `wait`
  only makes sense to a reader who already knows the operation exists, and
  review is an Issue State in the default Tracker Schema while waiting on a
  person is not a state.
- **A review-request Verb.** It would write an Issue State into the
  grammar, and a repo may delete that state.
- **A reply Verb for comments.** None of the three platforms threads the
  comments on an issue. Threaded replies belong to pull request review
  comments, outside this grammar.
- **Inline free text, even for a search query.** A file form would be
  needed beside it anyway.
- **A twin that refuses an Issue another Actor has claimed,** with
  `issue any release` the one way in. A small fix to an Issue in progress,
  a wrong priority say, then meant taking the holder's claim away, which
  disrupts more than the fix. A rule on the whole group granted
  `issue any release` anyway, so the refusal held only where a project
  pinned that one Verb.
- **A parent's claim covering its children.** One claim would reach every
  child with the default Verbs, close, delete, and merge included; every
  check would cost a lookup of the parent; and grandchildren would need a
  rule of their own.
- **Checking the parent when an Issue is put under it.** Filing found work
  under its parent is the ordinary case and would need the stricter grant,
  and a filer would leave the parent off to avoid the refusal.
- **The fallback Actor ID counted as an identity.** Every process without
  a session would share it, and an agent whose session identity went
  missing would pass as the owner of whatever was claimed under it.
- **No check on the link, parent, merge, reopen, and delete Verbs.** The
  Verbs that hide, move, or destroy an Issue would be the only ones
  without the guard that a close has.
- **Counting the filer as the owner while another Actor holds the claim.**
  A session that files Issues for others to work could then close or
  rewrite them under the worker.
- **A claim that names no Issue State.** The everyday pick-up would be
  two calls, a claim and then a move with a note of its own, and an Issue
  whose second call was forgotten would read as not yet started. Naming
  the state costs a restated value when the claim moves nothing. This
  was chosen to be tried, and is to be looked at again once a Wrapper is
  in use.
- **Closed-set values spelled as the Tracker Schema's names.** A name
  with a space must be quoted, a shell has three ways to quote it, and a
  prefix rule matches one. Forbidding spaces in the schema instead would
  take the readable names off the board people look at.
- **A Beads gate behind the waiting mark.** A gate also blocks closing the
  Issue and is the person's to resolve, so `issue close` and
  `issue human-input clear` would behave differently on Beads. Ready work
  leaves out a marked Issue instead, on every platform.
- **The waiting label declared in the Tracker Schema's label list,** under
  a fixed name or a field that names it. Every repo needs the mark and its
  name cannot vary, so a declared label only looks like a choice: an owner
  can rename or delete it, and the Verbs break.
- **`issue human-input request` with no state, or with no release.** With
  no state the Issue is left in the state it was worked in, with nobody
  working it. With no release the caller makes a second call, and a
  forgotten one leaves a waiting Issue claimed by a session that stopped.
- **Every Tracker Schema required to declare the duplicate and superseded
  Close Reasons,** or a field saying which Close Reason plays each part.
  The first binds every owner's schema for the sake of three Verbs. The
  second is more to declare and validate, and is worth another look if a
  repo wants other names.
- **Beads' status holding the open Issue State,** as custom statuses. A
  claim and a release each overwrite the status, so bdw would put the
  state back in a second write, and a claim in any state but one could
  not be shown. Recording nothing until Beads changes would leave an Issue
  released into review looking the same as one waiting to be built, so an
  agent's queue could not leave it out.
- **A check on whose Issue it is as a security boundary.** The Actor ID
  cannot bear that weight; the check is kept as a guard against mistakes.
