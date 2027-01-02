# bdw: design

How bdw runs its own Verbs on Beads, and why. What bdw is, what is built,
and how a passed-through call runs are in [index.md](index.md). The
Verbs' names, arguments, help form, and refusals are the
[Verb grammar](../verb-grammar/index.md)'s. Capitalized terms are defined
in [`LEXICON.md`](../../../LEXICON.md).

## Overview

bdw is two things in one executable while it is being rebuilt: a set of
Verbs of its own, and a pass-through to `bd` for everything those Verbs do
not cover yet. The Verbs replace the pass-through in the end
([ADR 0030](../../adr/0030-bdw-offers-only-its-own-verbs.md), bdw offers
only its own Verbs).

| Code | What it is |
|---|---|
| `cli/bdw` | The command. It decides which of the two a call is, and holds the pass-through |
| `cli/lib/beads/handlers.py` | What bdw declares to the shared Verb table: the handler of each Verb it has built, the Issue that builds each of the others, and its words on the help pages |
| `cli/lib/beads/runner.py` | `on_beads`, which makes a Verb's function a handler |
| `cli/lib/beads/bd.py` | The workspace's bd: finding it, the Actor's environment, the two probes, and one bd call |
| `cli/lib/beads/push_step.py` | The push that follows a call |
| `cli/lib/beads/output.py` | bdw's own lines on stderr |

The pass-through and the Verbs share the last three, so there is one
answer to which bd runs, as whom, in which workspace, and whether a push
follows.

## Which calls are bdw's

A call whose first word is one of the grammar's (`help`, `orient`,
`issue`, `tracker`) goes to the shared code that runs a Verb
(`verb_command.run`). Any other call passes through, `bdw` with no words
and `bdw --help` among them. bd has no command named `orient`, `issue`, or
`tracker`, so no spelling of bd's changes meaning.

`help` is the one word both have. `bdw help` alone, and `bdw help` with
one of the four words next, print bdw's own pages. With anything else next
it is bd's help, since bd's commands are still reached through bdw. bdw's
own page says so, and says how to list bd's commands.

bdw looks at the first word itself because the shared table has no answer
that means "not mine". It takes the words from the table and keeps no list
of its own.

A call to bdw's own Verbs never reaches the pass-through's refusals of
`--actor` and of the flags that name another database. It does not need
them: the shared parser refuses, exit 2, a flag the usage line does not
define and a value that begins with `-`, so nothing a caller writes can
reach bd as a flag.

## What surrounds a Verb

A Verb that runs bd is a function of two arguments: the call, parsed, and
the workspace's bd. `on_beads` makes it a handler, in this order:

1. **Open the workspace.** Find bd, set the Actor's environment, and make
   the two probes. A failure ends the call before the Verb runs.
2. **Run the Verb.**
3. **Print the failure**, if bd failed and the Verb did not deal with it:
   one line after `bdw:`, and the exit code it carries.
4. **Take the push step**, however the Verb ended. A Verb that stopped
   after its first write has still written.

Whether the call may write comes from the Verb's row in the shared table,
and from nowhere else. That one fact decides whether an unverified bd
version stops the call or only warns, and whether the call can owe a push.
A Verb whose row says it reads, and that tries to write, crashes: one of
the two is wrong.

A Verb whose row says it writes, and that ends before it has written
(somebody else holds the Issue, say), asks for no push.

## Running bd

A Verb calls bd through `Bd.read` and `Bd.write`. Each runs one bd command
with `--json` and returns what it printed, parsed. bd gets no standard
input, and nothing it prints reaches the caller: the Verb prints its own
answer, and bd's hints name raw `bd` commands that an agent is denied.

- **A read that does not answer in JSON** is a failure, exit 1.
- **A write that does not** returns nothing, and the Verb decides. The
  write has landed, and calling it a failure would invite a second one.
- **There is no timeout,** since a write cut short may or may not have
  landed.
- **`SIGTERM` is not forwarded,** as the pass-through does. There, the
  call is bd's and ends when bd does. A Verb may have more writes to make,
  and a bdw that outlived its `SIGTERM` would go on to make them. So bdw
  ends at once, and the bd command it had started is left to finish by
  itself. No push is requested then; the next write's push carries
  whatever landed.
- **An interrupt from the terminal** reaches bd as well. bdw waits for bd
  to end, makes no further call, says whether a write may have landed,
  and exits 130.

### What a failure means

A failure is an exception, `BdFailure`, that carries the exit code and the
reason, so that a Verb with several writes can catch it and put things
right. It says too whether the write may have landed all the same, in
which case there may be nothing to put right.

| bd says | Exit |
|---|---|
| An ID names no Issue | 3, naming each such ID |
| An ID is part of several Issues' IDs (bd takes a shortened ID where only one Issue matches) | 2, since a longer ID mends it |
| Anything else, a usage error included | 1, with bd's reason |
| Nothing, because a signal ended it | 1; for a write, with a warning that it may have landed |

A usage error of bd's is 1 here and 2 in the pass-through: the arguments
are bdw's, so the caller can do nothing about them.

When bd gives several reasons, the gravest decides the exit (1, then 2,
then 3) and all are printed. A line that only follows a reason decides
nothing. An ID that names nothing is an answer, and it
must not hide a database that could not be read.

bd 1.3.0's exit code and its JSON do not tell these apart, so bdw reads
its text, and each wording is pinned by a test:

- `bd show` and `bd dep list` with several IDs exit 0 when they find any of
  them, and name the ones they left out only on stderr, each in words of
  its own. bdw fails the whole call, so that a caller does not take a
  short answer for a complete one. A read that exits 0 beside any other
  line that begins with `Error` fails too. A write does not: it has landed.
- When `bd show` finds none of its IDs, its JSON says that no Issue
  matched, whatever went wrong. An ID that fits several Issues gets the
  same words. Only stderr tells them apart, so bdw reads stderr first
  there.
- `bd comments` and `bd label list` say it in one message, in their JSON.
- `bd children` of an ID that names nothing answers with an empty list and
  exits 0. bdw cannot see that from the answer: a Verb that asks for an
  Issue's children reads the Issue too.

Wording bdw does not recognize, such as a later bd's, is an exit 1 with
bd's own words. That is the safe way to be wrong: an agent stops and
reports, and does not take "no such Issue" as an answer.

bd's reason is its `Error:` line and the lines after it; without one, the
message in its JSON; without that, whatever it printed on stderr. Hints
are dropped from all three.

## Adding a Verb

1. Write it in `cli/lib/beads/` as a function of the call and the
   workspace's bd, under `on_beads`. A default Verb and its twin are one
   function: `call.verb.checks_ownership` says which was called.
2. Move its name, and its twin's, from `UNBUILT` to `HANDLERS` in
   `handlers.py`, and write its words in `HELP`.
3. Drop it from the Known gap in [index.md](index.md).

The shared tests fail while a Verb is in neither mapping, or in both, or
is built and has no words.

## Rejected alternatives

- **A Verb that checks for itself what follows a write.** The push, and
  the failure line, would be each Verb's to remember.
- **bd's failures turned into usage errors of the shared code.** That
  shape exits 2 and prints the Verb's usage line, which is wrong for a
  locked database and for an ID that names nothing.
- **An ID that names nothing found by a read before every call.** Every
  write Verb reads the Issue first anyway, and a read Verb would run bd
  twice to learn what the first answer says.
- **Passing bd's stderr on beside a Verb's answer.** It would tell an
  agent to run `bd history` and `bd gate resolve`, which its Permission
  rules deny.
