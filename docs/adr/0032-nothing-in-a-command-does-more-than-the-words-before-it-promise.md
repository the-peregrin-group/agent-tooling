---
date: 2026-12-30
status: current
---

# Nothing in a command does more than the words before it promise

**Context:** Permission rules match a command's prefix, so whoever writes or reviews a rule reads only the leading words, and a wildcard after them grants whatever may follow. Tools such as `find`, whose `-delete` and `-exec` turn a read into a write or into running anything, show how a harmless-looking prefix can hide a dangerous tail. Once risky operations ship as Verbs ([ADR 0031](0031-risky-operations-ship-as-verbs-and-permission-rules-decide-who-runs-them.md)), the names are the only thing a rule's author has to go on; the grammar is in the [Verb grammar design](../projects/verb-grammar/proposal.md).

**Decision:** Reading a Wrapper command left to right, no word, argument, or flag does more than the words before it promise, so the prefix a Permission rule grants is an honest ceiling on what it allows.

**Rationale:** A rule is only as safe as the most dangerous command its prefix can match, and this makes that command readable from the prefix alone.

## Consequences

- A noun (`issue`, `comment`, `tracker`) promises nothing, so Verbs of any risk may sit beneath it; a word that reads as a limit (`show`, `list`, `search`, `plan`) binds everything after it.
- An argument or flag chooses which Issue or which value and never turns a read into a write, adds a side effect, widens the target, skips a check, or names something to run or somewhere to write; there is no force flag.
- Something riskier gets a different prefix (`issue any close` beside `issue close`, `tracker apply` beside `tracker plan`).
- Whether a name promises enough is a judgement made when the Verb is named, and the design lists the cases that were not obvious; only the part about arguments can be tested.

## Alternatives Considered

### Flags may escalate if they are documented

**Description:** Allow a `--force` or a write mode on a read Verb, and rely on help and rule authors to know about it.
**Rejection rationale:** A prefix rule cannot see a flag, so every rule on that Verb would silently grant its most dangerous form.

### State the rule for flags only

**Description:** Forbid escalating flags and say nothing about the words of a Verb's name.
**Rejection rationale:** The same harm arrives through a name: a destructive Verb placed under a word that reads as a read would be granted by a rule meant for reads.
