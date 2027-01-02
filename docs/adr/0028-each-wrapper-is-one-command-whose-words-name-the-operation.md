---
date: 2026-12-06
status: current
---

# Each Wrapper is one command, and the words after it name the operation

**Context:** Every Verb was its own executable (`ghw-issue-create`, `fjw-pr-close`), so a help form could not be granted once for a whole Wrapper, and each new Verb was a new name on PATH for every consumer's Permission rules to learn. The shared grammar for issue Verbs ([ADR 0023](0023-issue-verbs-share-one-top-level-grammar.md), issue Verbs share one top-level grammar) needed one shape for an invocation before any Verb could be named. The grammar is in the [Verb grammar design](../projects/verb-grammar/proposal.md).

**Decision:** A Wrapper is a single command (`ghw`, `fjw`, `bdw`), and the fixed words directly after it name the Verb to run (`ghw issue close`), with every value the Verb takes coming after those words.

**Rationale:** A Permission rule matches a command's prefix, so naming the Verb in the leading words gives one rule per Verb, one rule for all of a Wrapper's help, and one rule for a whole group of Verbs, without a new executable for each.

## Consequences

- The names form a tree: a Verb is a leaf, a word with Verbs beneath it groups them and cannot itself be run.
- Verbs differ in how many words they take, so a rule's author reads the whole run of words, not a fixed number of them.
- Each Wrapper has both forms for a while (`ghw issue close` beside `ghw-pr-create`), until the pull request and git Verbs move.

## Alternatives Considered

### One executable per Verb

**Description:** Keep `ghw-issue-close` and its siblings, and add the new Verbs the same way.
**Rejection rationale:** Help would need one rule per Verb or a wildcard inside the command name, a group of Verbs could not be granted or denied as one, and the name carries no structure a reader can rely on across Wrappers.

### A dispatcher over the platform's own tool

**Description:** One command per Wrapper that forwards its arguments to `gh`, `bd`, or the forge API in that tool's own grammar.
**Rejection rationale:** It keeps each platform's grammar, so an operation would still be spelled three ways and a rule would be only as tight as the underlying tool's parser.
