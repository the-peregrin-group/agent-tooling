---
date: 2026-12-31
status: current
---

# A Verb that changes an Issue acts on the caller's own, and its twin under `issue any` acts on any

**Context:** The shared grammar for issue Verbs had to let a project grant an agent the routine changes to its own work without granting the same changes to everyone else's, and a Permission rule can match only the words of a command. The skills ask that one person or agent advance an Issue at a time and that changing an Issue that exists take more delegation than adding one. The grammar is in the [Verb grammar proposal](../projects/verb-grammar/proposal.md#issue-any-acting-on-any-issue).

**Decision:** A Verb that changes an Issue acts only on an Issue the caller has claimed, or filed and nobody else has claimed, and each such Verb has a twin under the `issue any` Verb Group that makes no such check and acts on any Issue, warning when another Actor holds the claim.

**Rationale:** The two grades are then two prefixes a Permission rule can tell apart, and whether to change work that someone holds stays a matter of judgement for the skills to state, as it is for a file another session is editing.

## Consequences

- A deny or a prompt on a Verb that makes the check holds only with the same rule on its twin, since the twin also acts on the caller's own Issue.
- No rule can grant "every Issue but the ones someone holds"; a project that wants a narrower grade allows the twins one by one.
- The check rests on the Actor ID, so it guards against mistakes and is not a security boundary, and a Verb that makes it refuses a session that has only the fallback Actor ID, as `issue claim` does.
- Holding the claim on a parent does not make its children the caller's, so a pass over a Branch Issue changes a child it did not file with a twin.

## Alternatives Considered

### A twin that refuses an Issue another Actor has claimed

**Description:** Three grades: the caller's Issues by the Verbs that make the check, unclaimed ones by the twins, and claimed ones only by first removing the claim with `issue any release`.
**Rejection rationale:** A small fix to an Issue in progress, a wrong priority say, then means taking the holder's claim away, which disrupts more than the fix, and a rule on the whole group grants the release anyway.

### No check and no twins

**Description:** Every Verb acts on any Issue, and the skills alone say whose Issue an agent may change.
**Rejection rationale:** A project could not then allow an agent to close its own finished work without allowing it to close anyone's, and a mistyped Issue ID would act.

### One Verb with a flag that lifts the check

**Description:** Keep one Verb per operation and add a flag for acting on an Issue that is not the caller's.
**Rejection rationale:** A prefix rule cannot reach a flag, so a rule that allows the Verb allows the unchecked form with it.

### The filer owns an Issue while another Actor holds the claim

**Description:** Count an Issue as the caller's whenever the caller filed it, claimed by someone else or not.
**Rejection rationale:** A session that files Issues for others to work could then close or rewrite them under the worker.

### A parent's claim covers its children

**Description:** Count the unclaimed children of an Issue the caller has claimed as the caller's.
**Rejection rationale:** One claim would reach every child without a twin, closing, deleting, and merging included, and every check would cost a lookup of the parent.
