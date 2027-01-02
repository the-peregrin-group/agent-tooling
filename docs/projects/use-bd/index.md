# use-bd: the Beads operating manual

## Overview

use-bd is the Skill that teaches agents how this ecosystem uses Beads
(`bd`) as its Issue Tracker, through [`bdw`](../bdw/index.md), the Beads
Wrapper. It installs machine-wide and serves every repo that uses Beads, so
it holds only what is the same everywhere; each repo states its own
conventions in a committed `.beads/PRIME.md`, which `bd prime` prints in
place of its default text, and its policy in its reviewed Permission rules.
Filing discipline is the generic `create-issue` Skill and the loop of
working an Issue is the generic `work-issue` Skill
([use-issues](../use-issues/index.md)); use-bd keeps what Beads adds.

The Skill is `skills/use-bd/`: `SKILL.md`, read on every load, and
`quirks.md`, read on need (the known behavior of the verified bd version).
Setting Beads up in a new repo is the `setup-issue-tracker` Skill's
`beads.md` ([use-issues](../use-issues/index.md)).
The Skill teaches only what works on `main`; it grows as the `bdw` changes
of the [version-one proposal](v1-proposal.md) ship, slice by slice, under
`agent-tooling-aio` (the use-bd epic). Branch Issues worked in passes are
[ADR 0009](../../adr/0009-branch-issues-are-worked-in-passes.md), amended
by [ADR 0024](../../adr/0024-a-pass-reorganizes-a-branch-issues-children.md)
(a pass reorganizes children, not only adds them); the pass rules
themselves are the `breakdown-issue` Skill's
([use-issues](../use-issues/index.md)), and use-bd keeps the Beads commands
for a pass. `bdw` carrying policy in tiers is
[ADR 0010](../../adr/0010-bdw-carries-beads-policy-in-tiers.md), which
[ADR 0030](../../adr/0030-bdw-offers-only-its-own-verbs.md) (bdw offers
only its own Verbs) supersedes for the rebuild.

Beside the Skill's markdown, `rules.json` is the canonical Beads
Permission rule set, as data: each repo on Beads carries it in its own
reviewed rules (policy never lives in a file an agent could edit to loosen
its own limits). `cli/use_bd_rules_test.py` checks that every `bdw`
command use-bd, `create-issue`, `work-issue`, and the Beads setup steps
teach as a call is allowed by it, and
holds the data to a frozen snapshot of its expanded rows
(`cli/use_bd_rules_snapshot_test_support.py`), so a change to the
canonical set shows in review as rows added or removed.

## Status

| Capability | State | Where |
|---|---|---|
| What Beads adds to working an Issue (the loop itself is `work-issue`): prime and gate check at session start, and Branch Issues in `bdw ready` | shipped | `skills/use-bd/SKILL.md` |
| The sub-agent rule (an agent sharing its session's Actor reads, files, and appends, never claims, closes, or rewrites) | shipped | `skills/use-bd/SKILL.md` |
| The Beads commands for a Branch Issue pass, practiced by hand (the pass rules are `breakdown-issue`'s) | shipped | `skills/use-bd/SKILL.md`; rules in `skills/breakdown-issue/SKILL.md` |
| What Beads adds to filing (the discipline itself is `create-issue`): label inheritance, acceptance criteria in the description file, closing a duplicate, context linked by metadata key (sizing a Leaf Issue is `breakdown-issue`'s; where context goes is `work-issue`'s) | shipped | `skills/use-bd/SKILL.md` |
| Free text through bd's existing file forms, switching to a file form when inline text is refused; the Beads spellings of description as state and notes and comments as log (the rule is `work-issue`'s) | shipped | `skills/use-bd/SKILL.md` |
| Work waiting on a human: gates, the `human` label, `branch` and `pr` metadata | shipped | `skills/use-bd/SKILL.md`; gate rules in `skills/use-bd/rules.json` |
| Friction reporting, and offering (never filing) upstream bug reports | shipped | `skills/use-bd/SKILL.md` |
| Known bd 1.3.0 behavior | shipped | `skills/use-bd/quirks.md` |
| This repo's conventions in `.beads/PRIME.md`, printed by `bd prime` | shipped | `.beads/PRIME.md` |
| `bdw` runs bd as a child process and points every help output and usage error at use-bd | shipped | `cli/bdw`; `skills/use-bd/SKILL.md` |
| `bdw` refuses flag-first calls, database-switching flags, a missing workspace config, and writes on unverified bd versions | shipped | `cli/bdw`; `skills/use-bd/SKILL.md` |
| One Actor ID per session, from the harness's session ID | shipped | `cli/lib/actor.py`; `cli/bdw` |
| This repo's Permission rules aligned with the Skill: raw `bd` and `beads` denied, the Skill's "never" calls denied or asked for, and its normal path allowed; the canonical set plus a local layer | shipped | `.claude/settings.json`; `cli/repo_policy_test.py` |
| The canonical Beads rule set shipped with the Skill as data, and a test that every `bdw` command use-bd, `create-issue`, `work-issue`, and the Beads setup steps teach is allowed by it | shipped | `skills/use-bd/rules.json`; `cli/use_bd_rules_test.py` |
| `bdw ready` without Branch Issues that have open children, and the pass rules enforced (claim refusal, claim release on breakdown, branch-kind check) | planned | [v1-proposal.md](v1-proposal.md); `agent-tooling-aio.4` |
| Filing through a validated graph plan (`bdw file graph`), with near-duplicate search, lint warnings, and a ready-work echo; other paths to structure denied | planned | [v1-proposal.md](v1-proposal.md); `agent-tooling-aio.5` |
| The repo's structured conventions file, label checks against its scheme, file forms for every free-text field, and the Docs Inbox Verb | planned | [v1-proposal.md](v1-proposal.md); `agent-tooling-aio.6` |
| A SessionStart hook that loads use-bd, and a hook refusing raw Beads calls | planned | [v1-proposal.md](v1-proposal.md); `agent-tooling-0s1.5`, `agent-tooling-0s1.6` |
| Formulas as templates for a Branch Issue's standard phases | planned | [v1-proposal.md](v1-proposal.md); `agent-tooling-sn6` |

### Known gaps

- The sub-agent rule cannot be enforced: nothing in a sub-agent's
  environment distinguishes it from its parent (`agent-tooling-jk2`).
- A title has no file form in bd 1.3.0, so a title that names the VCS is
  refused inline (`agent-tooling-84n3.10`, bdw issue edit and label, and
  `agent-tooling-84n3.7`, bdw issue create, which read a title from a
  file).
- A pass may move, split, or merge a child, but use-bd teaches no command
  for those, and reparenting has no Permission rule
  (`agent-tooling-pyu5`).
- The canonical rule set allows `bdw reopen` in the same tier as
  `bdw close`, though reopening is meant to need a higher permission tier
  than closing (`agent-tooling-2e4x`).
- The canonical rule set grants `bdw set-state` and `bdw update --status`,
  two writes that could record an open Issue State, though the Tracker
  Schema has only bdw's own Verbs set the label that records it, and no
  label set by hand until they do (`agent-tooling-u9n.24`).
- use-bd teaches a `human` gate for work that waits on a person, though
  the [Verb grammar](../verb-grammar/proposal.md) makes that mark a label
  only, with ready work leaving a marked Issue out. Until bdw's own list
  of ready work does that, the gate is what keeps a waiting Issue out of
  `bdw ready`, which ignores the label (`agent-tooling-84n3.6`, bdw
  issue list with ready work; `agent-tooling-84n3.17`, the skills teach
  the Verbs).
- `bdw close` does not record the Close Reason in the label the Tracker
  Schema gives it, and `bdw reopen` removes none: a close carries its
  Close Reason only in the text of its reason (`agent-tooling-84n3.12`,
  bdw issue close and reopen).
