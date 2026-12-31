---
date: 2026-12-07
status: current
---

# A label only the Wrapper sets records what a tracker has no field for

**Context:** The default Tracker Schema left open where an Issue State is recorded on a forge with no status mechanism (Forgejo always, GitHub without a linked board) and had each repo's owner designate it; it also had an agent attach by name the labels that stood for an Issue's kind and priority, and gave a Close Reason no home at all. The shared grammar for issue Verbs needed one answer so that a state or a Close Reason is named the same way on every platform. The outcome is described in the [use-issues design](../projects/use-issues/design.md#where-an-issue-state-is-recorded).

**Decision:** Where a tracker has no field that can hold an Issue's kind, priority, open Issue State, or Close Reason as the Tracker Schema declares it, the Wrapper records the value in a Stand-in Label that only the Wrapper creates and sets, and whether a field or a label is used follows from the platform, never from a choice each repo makes.

**Rationale:** An agent then names the Tracker Schema's value on every platform and never a label, and the one writer can keep each Issue to exactly one value.

## Consequences

- An Issue that is Closed is the forge's own closed; the open-state label holds open states only, and a Close Reason has a label of its own on every platform, Beads included.
- Nothing is added to the Tracker Schema's label definitions or its JSON block: the labels are derived from the states, kinds, priorities, and Close Reasons it already declares.
- The label Verbs refuse a Stand-in Label, which changes only through the Verb for its value.
- Where the platform has a close reason of its own, the Wrapper fills in the nearest match as well.
- On Forgejo the Wrapper uses exclusive scoped labels where the server has them, so the platform holds an Issue to one as well.

## Alternatives Considered

### The repo owner designates the place

**Description:** Keep the Tracker Schema's open slot and let each repo say where its states are recorded.
**Rejection rationale:** Every Wrapper would have to read and honour an open-ended designation, and two repos on one platform could record state differently for no gain.

### Only open and closed on a boardless forge

**Description:** Record no Issue State where the platform has no status mechanism, and omit the state Verbs there.
**Rejection rationale:** Ready work is defined by Issue State, so the skills that work and triage Issues could not run on such a repo.

### Require a project board on GitHub

**Description:** Make a linked board a precondition, so the board's status field always holds the state.
**Rejection rationale:** Forgejo would still need a carrier, so the label would exist anyway, and a board is setup a small repo may not want.

### A marker in a comment

**Description:** Record the state as a marked comment on the Issue.
**Rejection rationale:** Listing Issues by state would mean reading every Issue's comments.

### One label holding the open state or the Close Reason

**Description:** A single exclusive label whose values are the open states plus one closed value per Close Reason.
**Rejection rationale:** It differs from a board, whose status options have one `Closed`, so a Close Reason would be recorded in two shapes; a label of its own is the same on every platform.

### Agents attach declared labels by name

**Description:** Declare the kind, priority, and state labels in the Issue Label Schema and let agents add and remove them like any label.
**Rejection rationale:** Nothing then holds an Issue to one kind or one state, and an agent must know which platforms use a label and what it is called.
