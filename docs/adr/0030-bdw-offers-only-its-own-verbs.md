---
date: 2026-12-06
status: current
---

# bdw offers only its own Verbs and passes none of bd's commands through

**Context:** [ADR 0010](0010-bdw-carries-beads-policy-in-tiers.md) (bdw carries Beads policy in the lightest tier that suffices) had bdw pass most of bd's commands through untouched, intercept a few, and raise a few to Verbs of its own, and rejected replacing bd's whole surface with Verbs as a spinoff of bd. The shared grammar for issue Verbs ([Verb grammar design](../projects/verb-grammar/proposal.md)) cannot hold on a Wrapper whose commands are mostly another tool's grammar. It also asks for a Verb only for each operation in the core workflow ([ADR 0031](0031-risky-operations-ship-as-verbs-and-permission-rules-decide-who-runs-them.md), risky operations ship as Verbs), not for all of bd.

**Decision:** Everything bdw offers is a Verb on the shared grammar, and a bd operation that is not a Verb is unavailable through bdw, with raw `bd` still denied to agents.

**Rationale:** Only a Wrapper that owns every command it accepts can promise the same spelling as the other Wrappers and refuse what its usage lines do not define.

## Consequences

- Each bd operation in use today is sorted into one of four: an existing Verb, folded into one, a new Verb in the shared grammar, or dropped.
- bdw re-implements more of the path to bd than before, so a bd upgrade is checked against every Verb.
- An operation that is dropped is a person's to run until it earns a Verb.

## Alternatives Considered

### Keep the three tiers

**Description:** Leave pass-through as the default and raise operations to Verbs only where policy needs it, as ADR 0010 ruled.
**Rejection rationale:** bdw would then have two grammars, its own and bd's, and the skills would have to teach both, on the one platform this repo's own work runs on.

### Pass through only what the grammar does not cover

**Description:** Make the issue operations Verbs and keep passing the rest of bd through.
**Rejection rationale:** Whatever passes through is still bd's grammar under a prefix rule, so a rule on it is only as tight as bd's parser; an operation worth keeping is worth a Verb.
