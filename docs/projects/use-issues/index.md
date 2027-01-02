# use-issues: the Issue Tracker skill family

## Overview

"use-issues" names every issue-related Skill, script, and Wrapper as one
family: generic Skills split by the moment an agent needs them, a Knowledge
Skill for the fundamentals, platform Skills that only point at their
Wrapper, and Wrappers whose issue Verbs document themselves and share one
top-level grammar. It is being built in slices, and the Status table below
says which have shipped. The rest of today's issue guidance is the
`use-github` Skill (documented under [ghw](../ghw/index.md)), `use-bd`
([use-bd](../use-bd/index.md)), and `use-forgejo` ([fjw](../fjw/index.md)),
and they stay in force until the slice that replaces each one lands.

The design of what has shipped is in [design.md](design.md). The design of
the rest, its alternatives, the plan, and the approved requirements are
in the [proposal](2026-11-13-proposal.md); the decisions are ADRs 0017 to
0023,
[ADR 0024](../../adr/0024-a-pass-reorganizes-a-branch-issues-children.md),
which amends ADR 0009 (Branch Issues are worked in passes) so that a pass
reorganizes children, not only adds them, and
[ADR 0025](../../adr/0025-the-tracker-schema-is-one-markdown-file-with-one-json-block.md)
(the Tracker Schema is one Markdown file with one JSON block), amended by
[ADR 0027](../../adr/0027-the-tracker-schema-block-holds-state-order-entry-state-close-reasons-and-colours.md)
(the block also holds the state order, the Entry State, the Close Reasons,
and every colour). The work is
tracked under `agent-tooling-u9n` (split the Issue
Tracker skills into a generic layer and platform layers). The Wrapper work is
three child epics of it, `agent-tooling-84n3` (bdw), `agent-tooling-fyxo`
(ghw), and `agent-tooling-1vr` (fjw), which all build to the shared
[Verb grammar](../verb-grammar/index.md); the triage scripts are an epic
of their own, `agent-tooling-2340`.

## Status

| Capability | State | Where |
|---|---|---|
| The default Tracker Schema, with its Issue State Diagram | shipped | `skills/setup-issue-tracker/TRACKER.default.md`; [design](design.md) |
| This repo's own Tracker Schema, copied from the default and customized | shipped | `TRACKER.md` |
| A reader for the Tracker Schema's JSON block that keeps what is valid, warns about the rest, and tells a complete section from one that lost entries, and a test that the default and this repo's copy read with no problem | shipped | `cli/lib/tracker_schema.py`; [design](design.md#the-reader) |
| `know-issues`, the Knowledge Skill for the issue fundamentals | shipped | `skills/know-issues/SKILL.md`; documented under [know](../know/index.md) |
| `create-issue`, generic, against today's Verbs | shipped | `skills/create-issue/SKILL.md` |
| `work-issue`, generic, against today's Verbs | shipped | `skills/work-issue/SKILL.md` |
| `breakdown-issue`, for Branch Issue passes | shipped | `skills/breakdown-issue/SKILL.md` |
| `triage-issues` read against the Issue State Diagram | shipped | `skills/triage-issues/SKILL.md`; [design](design.md#triage-issues) |
| `setup-issue-tracker`, generic, with each platform's setup steps read on demand | shipped | `skills/setup-issue-tracker/SKILL.md`; [design](design.md#setup-issue-tracker) |
| Beads setup steps, each marked the agent's or the owner's: init and its cleanup, `PRIME.md`, Permission rules, pinning bd | shipped | `skills/setup-issue-tracker/beads.md` |
| bdw rebuilt with its own issue Verbs and per-Verb help; `use-bd` as a failsafe pointer | planned | [proposal](2026-11-13-proposal.md), slice 4; [Verb grammar](../verb-grammar/proposal.md); `agent-tooling-84n3` |
| ghw issue Verbs on the shared grammar, with Forge identity | planned | [proposal](2026-11-13-proposal.md), slice 5; [Verb grammar](../verb-grammar/proposal.md); `agent-tooling-fyxo` |
| fjw issue Verbs on the shared grammar, and the triage scripts as Wrappers | planned | [proposal](2026-11-13-proposal.md), slice 6; [Verb grammar](../verb-grammar/proposal.md); `agent-tooling-1vr`, `agent-tooling-2340` |
| Stage-aware blocking | planned | [proposal](2026-11-13-proposal.md), R27; `agent-tooling-aas0` |
| Source-taking forms of high-judgement Verbs | proposed | [proposal](2026-11-13-proposal.md), R46's note; `agent-tooling-zkox` |

### Known gaps

- Only ghw's label Verbs, its board Verbs, and `ghw-orient` read a repo's
  `TRACKER.md`; every other Verb neither follows its schema nor warns
  about its defects as [the design](design.md#how-a-wrapper-uses-the-schema)
  says; the lines below are the parts (`agent-tooling-u9n`).
- ghw filing sets no priority or Entry State, and ghw closing carries no
  Close Reason (`agent-tooling-u9n.22`).
- Nothing checks that a repo's Beads holds the kinds, priorities, and
  labels its Tracker Schema declares (`agent-tooling-u9n.23`).
- fjw has no issue or label Verbs, and no design for them that follows
  the Tracker Schema: the one earlier proposal is superseded and was never
  built (`agent-tooling-u9n.25`).
- `setup-issue-tracker` cannot register a repo's Forge identities: ghw has
  none yet and acts as whoever `gh` is authenticated as, and fjw has only
  its one machine account (`agent-tooling-fyxo`, `agent-tooling-1vr`).
- On Beads, no shipped tool expands the canonical Permission rules into a
  repo's settings, so the setup steps point at a test-support function to
  copy (`agent-tooling-j6x`).
- This repo's `TRACKER.md` declares no `meta` kind, because it is not a
  registered Beads type, and some imported Issues still carry GitHub type
  labels the schema does not declare (`agent-tooling-aio.7`).
- On a forge with no board, no Wrapper creates, sets, or reads the label
  that [records an open Issue State](design.md#where-an-issue-state-is-recorded),
  so such a repo records no state beyond open and closed
  (`agent-tooling-fyxo.5`, ghw's tracker Verbs create the Stand-in Labels,
  and `agent-tooling-fyxo.13`, ghw's claim, release, and move set the
  state; `agent-tooling-u9n.25`, scope fjw's issue Verbs).
- No Wrapper records a Close Reason in
  [its own label](design.md#where-a-close-reason-is-recorded): on Beads
  and Forgejo a close carries it only in the prose of its reason, and on
  GitHub only in its comment (`agent-tooling-84n3.1`, scope the bdw
  rebuild; `agent-tooling-fyxo.14`, ghw's close and reopen carry the Close
  Reason; `agent-tooling-u9n.25`, scope fjw's issue Verbs).
- The Tracker Schema says a label that carries a kind, a priority, an open
  state, or a Close Reason is the Wrapper's own, set only through the Verb
  for that value. ghw still takes Kind Labels, priority labels, and labels
  named for an Issue State by name, as `create-issue`, `work-issue`, and
  `use-github` teach it today (`agent-tooling-fyxo.11`, ghw's filing sets
  kind, priority, and state itself; `agent-tooling-fyxo.15`, ghw's edit
  and label Verbs).
- The lexicon and the Tracker Schema say the label that marks an Issue as
  waiting on a person is the Wrapper's own, set only through its Verb.
  Both Tracker Schemas still declare `human` as an Issue Label, and the
  Skills attach it by name (`agent-tooling-u9n.30`, the Wrappers own the
  label that marks an Issue as waiting on a person).
- On Beads nothing records which open Issue State an Issue is in: the
  state is a Stand-in Label that bdw does not set yet
  (`agent-tooling-84n3.1`, scope the bdw rebuild).
- The `triage-issues` Skill is generic, but its GitHub scripts still read
  the `TRIAGE.md` profile and work to the eight `Status` options boards
  carried before the board followed the Tracker Schema, so they do not
  work on a board whose options follow the default's states
  (`agent-tooling-2340.3`, `agent-tooling-2340.4`).
- An unattended GitHub pass cannot put a finding on the affected issue with
  the `human` label, so it lists findings in its digest instead
  (`agent-tooling-u9n.13`); and it cannot read an issue's body, its
  comments, or its own digest, so it cannot judge a bar that depends on
  what an issue says or carry a finding forward (`agent-tooling-u9n.14`).
- No triage pass has run end to end with real writes
  (`agent-tooling-8y73`).
- There is no triage tooling for Beads: a pass is run by hand, with nowhere
  to record when it last looked at an Issue and no way to tell its own
  writes from activity (`agent-tooling-53af`).
