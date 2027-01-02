# The Verb grammar

## Overview

The Verb grammar is the one way an issue operation is spelled on every
Wrapper. bdw (Beads), ghw (GitHub), and fjw (Forgejo) each become a single
command whose leading words name the Verb (`ghw issue close`,
`bdw issue close`), with the same arguments in the same order, the same
help form, and the same exit codes. A skill can then name a Verb in one
sentence for every platform, a Permission rule is written the same way
everywhere, and an agent that knows one Wrapper knows the others.

It covers `help`, `orient`, the `issue` Verb Group, and the `tracker` Verb
Group. Pull request and git Verbs are outside it (`agent-tooling-u21p`).

[proposal.md](proposal.md) is the contract, a proposal revised in place
until a Wrapper is built on it: the shape of an invocation, every Verb
with its usage line and what it carries, the rules on arguments and
flags, and how a Wrapper may differ. It was checked on paper in the
[2026-12-31 paper checks](2026-12-31-paper-checks.md); their
[addendum](2027-01-01-paper-checks-addendum.md) says how far they still
hold.

Shared code holds the Wrappers to it ([design.md](design.md)). Each
Wrapper's own project says what it has built of the grammar.

The decisions behind it:
[ADR 0028](../../adr/0028-each-wrapper-is-one-command-whose-words-name-the-operation.md)
(each Wrapper is one command),
[ADR 0029](../../adr/0029-the-issue-verb-grammar-is-the-same-on-every-platform-unless-that-is-impossible.md)
(the same grammar on every platform),
[ADR 0030](../../adr/0030-bdw-offers-only-its-own-verbs.md) (bdw offers
only its own Verbs),
[ADR 0031](../../adr/0031-risky-operations-ship-as-verbs-and-permission-rules-decide-who-runs-them.md)
(risky operations ship as Verbs),
[ADR 0032](../../adr/0032-nothing-in-a-command-does-more-than-the-words-before-it-promise.md)
(nothing does more than the words before it promise),
[ADR 0033](../../adr/0033-a-wrapper-set-label-records-what-a-tracker-has-no-field-for.md)
(Stand-in Labels),
[ADR 0034](../../adr/0034-a-verb-acts-on-the-callers-own-issue-and-its-twin-on-any.md)
(whose Issue a Verb acts on), and
[ADR 0035](../../adr/0035-a-forge-write-carries-the-actor-id-only-in-a-comment-or-a-description.md)
(which forge writes carry the Actor ID).

## Status

No Wrapper implements the grammar yet. Today's Verbs are the separate
`ghw-*` and `fjw-*` executables and bdw's pass-through to `bd`, which each
Wrapper's own project documents.

| Capability | State | Where |
|---|---|---|
| bdw's Verbs on the grammar | planned | [proposal](proposal.md); `agent-tooling-84n3` (the bdw rebuild), scoped by `agent-tooling-84n3.1` |
| ghw's issue and tracker Verbs on the grammar | planned | [proposal](proposal.md); `agent-tooling-fyxo` (ghw's issue Verbs), scoped by `agent-tooling-fyxo.1` |
| fjw's issue and tracker Verbs on the grammar | planned | [proposal](proposal.md); `agent-tooling-1vr` (fjw's issue Verbs), scoped by `agent-tooling-u9n.25` |
| The changes to the grammar that fjw's scoping found: fjw builds the `issue parent` Verbs on a dependency and the child's marker, a Stand-in Label is named `<what>/<token>` on every Wrapper, a read's labels leave out Stand-in Labels, what a list cut short says on fjw, and fjw's cells of "What differs by platform" | proposed | [proposal](proposal.md#proposed-changes-not-yet-ratified), argued in [fjw's proposal](../fjw/grammar-verbs-proposal.md#changes-to-the-grammar); `agent-tooling-u9n.38` (the grammar and the Verb table take them once ratified) |
| The shared Verb table with its test, the token function, and the argument parser | shipped | [design](design.md); `cli/lib/verbs.py`, `cli/lib/tokens.py`, `cli/lib/verb_arguments.py` |
| One form of usage errors and help pages for every Wrapper, from the shared Verb table | shipped | [design](design.md#running-an-invocation); `cli/lib/verb_command.py`, `cli/lib/verb_help.py` |
| A Verb that splits one Issue into several | proposed | `agent-tooling-yi0j` (add a split Verb, with the manifest format it needs) |

### Known gaps

- Reading a Tracker Schema does not report two names that share a token,
  or a name whose token is empty, though the grammar calls both problems
  in the schema (`agent-tooling-u9n.31`).

What each Wrapper lacks is in its own Known gaps
([bdw](../bdw/index.md), [ghw](../ghw/index.md), [fjw](../fjw/index.md)).
