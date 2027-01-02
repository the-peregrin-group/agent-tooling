# The Verb grammar: paper checks, addendum of 2027-01-01

This document captures state as of 2027-01-01. For current state, see
[index.md](index.md) and [proposal.md](proposal.md).

The [2026-12-31 paper checks](2026-12-31-paper-checks.md) read a draft of
the grammar. An independent review of the grammar as it merged found that
the checks describe that draft and not what merged, and the maintainer
then ruled on the review's findings, which changed the grammar again. This
addendum says how far the checks still hold, corrects what they misfiled,
and walks the one rule the rulings changed most. It read
[proposal.md](proposal.md) as revised on 2027-01-01, the revision it was
committed with. Nothing was run against a tracker.
Capitalized terms are defined in [`LEXICON.md`](../../../LEXICON.md).

## What the checks checked, and what the grammar is now

| | The draft the checks read | The grammar on 2027-01-01 |
|---|---|---|
| Verbs | 49 | 57 |
| `issue any` twins | 15 | 23 |
| Beads cannot do | 4 (`issue comment edit`, `delete`, and their twins), with `issue move` and its twin left out by the Tracker Schema | 4, the same; `issue move` and its twin are present |
| GitHub cannot do | 0 | 0 |
| Forgejo cannot do | 3 (`issue parent set`, `clear`, `create`) | 6, those and their twins |

The eight twins the draft lacked are those of the link, parent, merge,
reopen, and delete Verbs. The checks record the decision to add them, and
their counts and tables were not redone after it.

What still holds: the per-platform findings about what each tracker can
do, which rest on the platforms and not on the grammar's shape, and
everything under "What was not verified". What does not:

- **The counts above,** and "Forgejo cannot do 3".
- **The Beads rows that describe a gate** behind the waiting mark. The
  mark is a label on every platform and no gate is involved, as the checks'
  own decisions section records.
- **"Partly" on Beads.** Eight Verbs were counted as only partly possible,
  mostly because the `<state>` argument had nowhere to go. An open Issue
  State on Beads is now a Stand-in Label that bdw sets, so that cause is
  gone. The eight were not recounted.
- **The skill walk's totals** (131 operations: 37 fit, 67 with a gap, 17
  with no Verb). They are the draft's. The corrections the checks list
  closed some of the gaps, and nothing counted how many remain. Only the
  ownership rule was walked again, below.
- **The Permission rule examples,** corrected below.

## Corrections to the checks

- **`orient` before a Forge identity is registered** is listed under
  "Proposed in the design", and the design proposed nothing for it:
  `orient` takes `<where>`, which on a forge includes an identity. It
  belongs with what was handed to the forge scoping tasks
  (`agent-tooling-fyxo.1`, scope moving ghw's issue Verbs onto the
  grammar; `agent-tooling-u9n.25`, scope fjw's).
- **"Kind of act" for `issue link add`** is listed as corrected, and the
  design still graded it an addition. The proposal now grades a blocking
  link as a change.
- **How a write with no text carries the Actor ID** was handed to all
  three scoping tasks. It is one decision for both forge Wrappers and now
  has one owner (`agent-tooling-u9n.28`, decide how a forge write with no
  text carries the Actor ID).
- **"A higher-tier write"** says a rule on `issue any` covers every Verb
  that acts on an Issue that is not the caller's. A twin acts on any
  Issue, the caller's own included.
- **"A deny that holds"** says `Bash(ghw issue delete *)` under `deny`
  cannot be reached by another spelling. It can: `issue any delete`
  deletes too. A deny or a prompt on a default Verb that has a twin
  holds only with the same rule on the twin.

## The ownership rule, walked again

The rule as it stands: a default Verb that changes an Issue acts only on
the caller's Issue (one it holds the claim on, or one it filed in this
session that nobody else has claimed), and its `issue any` twin acts on
any Issue, warning when another Actor holds the claim. A default Verb
is any `issue` Verb outside `issue any`: the reads, `issue create`,
`issue comment add`, and `issue claim` are default Verbs that make no
check and have no twin. Each operation below is one the skill asks for,
with the Verb that carries it.

**work-issue**

| Operation | Verb | Default Verb enough? |
|---|---|---|
| Find and read ready work | `issue list --ready=yes`, `issue show` | yes: reads have no check |
| Claim | `issue claim` | yes: no check; the platform refuses a second claim where it can |
| Append what is learned, to any Issue | `issue comment add` | yes: no check |
| Rewrite the description of the Issue being worked | `issue edit body` | yes: the caller holds the claim |
| File work found along the way, under its parent | `issue create --parent=` | yes: no check, and a warning when the parent is claimed by another |
| Show that the Issue waits on a person | `issue human-input request` | yes: the caller holds the claim |
| Clear that mark when the work is taken up again | `issue claim`, then `issue human-input clear` | yes, once claimed |
| Clear one's own mark without claiming | `issue any human-input clear` | no, unless the caller filed the Issue in this session: the request gave the claim up |
| Hand to review, stop unfinished, close finished work | `issue release`, `issue close` | yes: the caller holds the claim |
| List what the caller still holds before stopping | `issue list --claimed=mine` | yes |
| Refine an Issue the caller filed in an earlier session | `issue any edit …` | no: "filed by the caller" holds only within the session that filed |
| Link, move, or reopen an Issue that is not the caller's | `issue any link add`, `issue any move`, `issue any reopen` | no, which fits the skill: a reopen needs more authority than a close |

**breakdown-issue**

| Operation | Verb | Default Verb enough? |
|---|---|---|
| Claim the Branch Issue and read its children | `issue claim`, `issue list --parent=` | yes |
| Add a child | `issue create --parent=` | yes |
| Rewrite the Branch Issue, release it, or verify and close it | `issue edit body`, `issue release`, `issue close` | yes: the caller holds the claim |
| Close a child that is not wanted | `issue any close` | no, unless the pass filed the child |
| Move a child out from under the Branch Issue | `issue any parent clear`, `issue any parent set` | no, unless the pass filed the child |
| Rewrite a child whose boundary is wrong | `issue any edit body` | no, unless the pass filed the child |
| Change a child's kind, priority, or labels | `issue any edit kind`, `issue any edit priority`, `issue any label add` | no, unless the pass filed the child |
| Link existing children to each other | `issue any link add` | no, unless the pass filed the child the link is added to |
| Merge children | `issue any merge` | no, unless the pass filed every one |
| Put existing Issues under a new parent | `issue any parent create` | no, unless the pass filed every one |
| Split a child | none | no Verb yet (`agent-tooling-yi0j`, add a split Verb) |

What the walk shows:

- Everything an agent does to the Issue it is working has a default Verb.
- A reorganizing pass over a Branch Issue needs `issue any` for every
  change to a child that an earlier session filed. The skill already
  grades those as acts that may be denied or asked, so a project that
  wants unattended passes grants the twins it is comfortable with.
- Two limits come from how ownership is told, not from the rule: a filer
  loses the default Verbs on its own Issue when its session ends, and the
  check cannot tell a sub-agent from the session it shares an Actor ID
  with.
- Where a skill says to ask before touching work someone holds, the
  Wrapper warns and does not refuse. That stays the skill's discipline.

## What was not verified

Nothing here was run. The walk shows that a Verb exists for an operation
and which grade it falls in, not that a Wrapper carries it out. The
131-operation walk was not repeated as a whole.
