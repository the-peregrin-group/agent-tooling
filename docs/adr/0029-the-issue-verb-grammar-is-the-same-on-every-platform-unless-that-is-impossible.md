---
date: 2026-12-20
status: current
---

# The issue-Verb grammar is the same on every platform unless the platform makes that impossible

**Context:** [ADR 0023](0023-issue-verbs-share-one-top-level-grammar.md) (issue Verbs share one top-level grammar) fixed the shared nouns and verbs and the leading positions, left the rest of a Verb's arguments to follow its platform, and rejected a grammar identical to the last argument because a platform that lacks a capability would be given a spelling that lies. Writing the grammar out showed that the objection is met by omitting, with a reason, the Verb a platform cannot do, and that otherwise an agent, a skill, or a Permission rule author who knows one Wrapper knows only the first words of the others. The grammar is in the [Verb grammar design](../projects/verb-grammar/proposal.md).

**Decision:** The goal is that an issue Verb has the same name, arguments, flags, closed-set words, help form, and exit codes on every Wrapper, and a Wrapper departs from that shared form only where its platform makes it functionally impossible, saying so in its help.

**Rationale:** A grammar that is predictable to the last argument lets one skill sentence, one rule, and one habit serve every platform, and each departure costs that everywhere it appears.

## Consequences

- There is no platform-only Verb: a Verb one platform needs joins the shared grammar, and the Wrappers whose platforms cannot do it omit it with a reason.
- A flag or a closed-set value a platform cannot honour is refused with a reason, never ignored.
- The same name does not carry the same guarantee everywhere (a claim is atomic on Beads and a comment on a forge), so each Verb's help states its guarantee on that platform.
- The closed-set words are the Tracker Schema's, and each Wrapper translates them to what its platform holds.
- Forcing one form on unlike platforms may prove wrong in practice; that risk was accepted to find out.

## Alternatives Considered

### Arguments follow the platform

**Description:** Keep ADR 0023 as written: shared names and leading positions, with each Wrapper free in the rest.
**Rejection rationale:** Every Verb would then need per-platform usage in the skills or a help lookup before each call, which is the cost the shared grammar exists to remove.

### Platform-only Verbs beside the shared ones

**Description:** Let a Wrapper add Verbs that only its platform has.
**Rejection rationale:** Each one is a place where the Wrappers' trees differ, and an agent could no longer tell a missing Verb from one that was never part of the grammar.

### A closed list of permitted differences

**Description:** Name the few ways a Wrapper may differ and allow no others.
**Rejection rationale:** The list would be guessed before any Wrapper is built on the grammar; a stated goal with one test, functional impossibility, handles the cases nobody has met yet.
