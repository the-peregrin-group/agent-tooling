---
date: 2026-12-30
status: current
---

# Risky operations ship as Verbs, and Permission rules decide who runs them

**Context:** [ADR 0017](0017-delegation-is-expressed-as-permission-rules-on-situation-split-verbs.md) (delegation is expressed as Permission rules on situation-split Verbs) put policy about who may act into Permission rules, but did not say whether a Wrapper should offer an operation an agent should rarely or never run alone, such as deleting an Issue, removing another session's claim, or editing a comment. The first list of issue Verbs left those out as a safety measure. The grammar is in the [Verb grammar design](../projects/verb-grammar/proposal.md).

**Decision:** A Wrapper has a Verb for every operation in the core workflow that people and agents need, however risky, and none is left out because it should be attended-only.

**Rationale:** A rule can allow, ask, or deny a Verb that exists, and an `ask` rule a person approves case by case is far more useful than an operation that is absent and falls back to the raw tool or to the person's own hands.

## Consequences

- Which operations are core is a design decision, made when a Verb is proposed; an operation outside the core has no Verb.
- A Wrapper lacks a Verb for two reasons only: its platform cannot do the operation, or the operation is outside the core workflow.
- A consumer's rule set carries the safety that omission used to give, so a repo that grants a Wrapper broadly must deny or ask the destructive Verbs by name.

## Alternatives Considered

### Leave out what agents should not do

**Description:** Offer only the Verbs that are safe to allow, and keep destructive or cross-session operations out of the Wrapper.
**Rejection rationale:** It decides every repo's policy in the tool, for all time, and takes away the attended case where a person wants the agent to do the act with their approval.

### A Verb for every operation the platform has

**Description:** Mirror the platform's whole surface as Verbs.
**Rejection rationale:** Verbs are an editorial choice shaped by the workflow the Wrapper supports; mirroring the platform brings back its grammar and its surprises.
