---
date: 2027-01-01
status: current
---

# A forge write carries the Actor ID only when it leaves a comment or a description

**Context:** [ADR 0018](0018-every-forge-operation-names-its-forge-identity.md) (every forge operation names its Forge identity, and every write carries the Actor ID) has every write marked, but a label, a link, a board field, a kind, a priority, or a parent has nowhere to put the mark. An independent review of the [Verb grammar](../projects/verb-grammar/proposal.md#issue-any-acting-on-any-issue) found that gap, and ghw and fjw would each have answered it alone. The maintainer ruled to "exclude those writes for the foreseeable future".

**Decision:** A forge write carries the Actor ID when it leaves a comment or the description of an Issue or a pull request, and the Wrapper leaves every other forge write unmarked, with no companion comment and no local log.

**Rationale:** The check on whose Issue it is reads only claims, releases, filings, and comments, which all carry text, so marking the other writes would add cost and noise to every Issue and serve no check.

## Consequences

- Under one Forge identity, nobody can tell which session changed a label, a link, or a field, and under a person's own account nobody can tell whether the person or an agent did.
- A title change is unmarked too, although the ruling did not name titles: it leaves no comment or description.
- The same holds for the other writes the ruling did not name: a deletion, a pull request merge, clearing the mark that an Issue waits on a person, and a change to the tracker's own labels or board.

## Alternatives Considered

### A companion comment for each write with no text

**Description:** The Wrapper posts a comment that carries the Actor ID beside each such write.
**Rejection rationale:** Each write then costs a second request and a notification, comments about labels and fields bury the discussion, and a failed second request leaves the write unmarked anyway. Deleting an Issue leaves nothing to comment on.

### The forge's own event log

**Description:** Rely on the events the forge records for a label, link, or field change.
**Rejection rationale:** The log names the account and not the session, so it cannot tell apart two sessions, or an agent and a person, that share one account; GitHub also records no event for a change to a board's Priority or Size field.

### A log on the local machine

**Description:** The Wrapper records each such write and its Actor ID in a file on the machine it runs on.
**Rejection rationale:** Nobody reading the Issue, or working from another machine, can see it.
