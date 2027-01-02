# gitw

## Overview

gitw is the Wrapper over git, paired with the `use-git` Skill. The Skill
carries git discipline for agents: never act on unverified-fresh state,
work on your own branch in your own worktree, keep history semi-linear
with integration bubbles. The Wrapper carries every mutating git operation
as a Verb with a rigid positional form that a Permission rule can pin by
Roster label and Branch prefix, so no consumer needs raw mutating `git`.
Reads stay raw git under a curated, audited set of Permission rules.

Code: the `cli/gitw-*` Verbs over `cli/lib/git/` and the shared
`cli/lib/`, and `skills/use-git/SKILL.md`. How and why:
[design.md](design.md). Dated docs beside it:
[trunk-sync.md](trunk-sync.md) (proposal, now built) and
[read-allowlist-audit.md](read-allowlist-audit.md) (audit).

## Status

| Capability | State | Where |
| --- | --- | --- |
| Orient: identity check, fetch, branch/dirt/ahead-behind report | shipped | `gitw-orient` |
| Start or resume a branch from the authoritative default | shipped | `gitw-branch-start` |
| Commit all or by pathspec, with sweep guard and `Executed-By` trailer | shipped | `gitw-commit` |
| Rebase own branch onto the default branch or a named base branch, with conflict stop, continue, abort | shipped | `gitw-rebase` |
| Push own branch under lease, or move a named pointer ref | shipped | `gitw-push` |
| Direct integration: bubble onto a base branch under an exact lease, with `Executed-By` trailer | shipped | `gitw-integrate` |
| Scope a mutating Verb to any branch except the default with a bare `/` prefix | shipped | `gitw-branch-start`, `gitw-commit`, `gitw-rebase`, `gitw-push`, `gitw-integrate` |
| Roster registration ceremony | shipped | `gitw-repo-register` |
| Git discipline for agents (hygiene, modes, history policy, Verb usage) | shipped | `use-git` Skill |
| Fast-forward the primary checkout's local default branch | shipped | `gitw-trunk-sync` |

### Known gaps

- The Verbs do not yet meet the lexicon's rules for a Verb: each is its
  own executable, not a word after one `gitw` command
  (`agent-tooling-u21p`, the git and pull-request Verbs meet the lexicon's
  rules for a Verb).
- Mutating Verbs refuse a cwd admitted only by `operable_from` (exit 4),
  while `use-git` still promises cross-repo writes under that interlock
  (`agent-tooling-1790288522193-11-242cbfe6`).
- The Verbs still exit the earlier seven-code taxonomy, not the six-code
  Exit-code contract (`agent-tooling-cjvo.6`).
- No Verb reconciles an agent's own branch after someone else rewrote it
  on the remote: the lease refuses, and only a raw push gets past it
  (`agent-tooling-kjiy`).
