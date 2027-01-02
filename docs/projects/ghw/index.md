# ghw: the GitHub Wrapper and its Skills

## Overview

ghw is the Wrapper over GitHub: every GitHub write an agent is allowed to make
goes through one of its twelve `ghw-*` executables, each a Verb shaped so a
Permission rule can grant it at exactly the intended scope. Raw `gh` cannot be granted that
way: its flags are freely ordered, mutations hide behind `gh api`, and "write
to this repo only" or "comment but never merge" is inexpressible as a command
prefix. The Verbs pin everything blast-radius-relevant (repo, mode, base
branch, field name) in fixed positional order, enforce the ecosystem's label
and board contracts in code, and resolve GitHub's name-to-ID mappings
internally, so agents never handle node IDs.

Three Skills sit on top. `use-github` teaches day-to-day issue and PR work
through the Verbs; the discipline of filing is the generic `create-issue`
Skill and that of working and changing an issue is `work-issue`
([use-issues](../use-issues/index.md)), and `use-github` keeps GitHub's
mechanics for them. The generic `setup-issue-tracker` Skill
([use-issues](../use-issues/index.md)) bootstraps a repo's labels and board
through its bundled GitHub steps. The generic `triage-issues` Skill
([use-issues](../use-issues/index.md)) has its GitHub mechanics here: six
`triage-*` scripts, the only writes an unattended pass is granted.

Beside the executables is `ghw`, one command on the shared
[Verb grammar](../verb-grammar/index.md), which is to take over their
issue, label, and board work. `ghw help` lists its Verbs; the Known gaps
say which are not built.

How and why it works: [design.md](design.md).

## Status

| Capability | State | Where |
|---|---|---|
| Orientation: repo identity, labels, linked boards, priority regime, board conformance, Tracker Schema warnings | shipped | `ghw-orient` |
| Issue filing under the label attachment contract, from the repo's Tracker Schema | shipped | `ghw-issue-create` |
| Issue comment, label edit, retitle, body rewrite | shipped | `ghw-issue-comment`, `ghw-issue-edit` |
| Issue close with a mandatory reason | shipped | `ghw-issue-close` |
| Issue relationships: sub-issues and blocked-by | shipped | `ghw-issue-link` |
| Board field writes (Priority, Status, other single-selects), with Status and Priority values held to the repo's Tracker Schema | shipped | `ghw-board-set` |
| Label sync to the repo's Tracker Schema, with deletion as a separate grantable mode | shipped | `ghw-label-sync` |
| Board sync to the repo's Tracker Schema and new-board creation, with removing options as a separate grantable mode that moves every item first | shipped | `ghw-board-sync` |
| PR create, comment, and gated merge | shipped | `ghw-pr-create`, `ghw-pr-comment`, `ghw-pr-merge` |
| Day-to-day issue and PR conventions | shipped | `use-github` |
| Repo tracking bootstrap: labels, board, backlog import | shipped | `skills/setup-issue-tracker/github.md` |
| GitHub mechanics of a triage pass: bulk reads and bounded unattended writes | shipped | `triage-*` scripts |
| Scheduled unattended triage via a guard-script background job | shipped | [DEPLOYMENT.md](../../../skills/triage-issues/reference/DEPLOYMENT.md) |
| Exit codes per the [Exit-code contract](../../index.md#exit-code-contract), with `gh` and API failures classified in one place | shipped | `lib/github/gh.py`, each Verb |
| `ghw` as one command: a help page for every Verb and Verb Group, and the shared grammar's refusals | shipped | [design](design.md#the-one-command); `ghw`, `lib/github/handlers.py` |
| Issue and tracker Verbs on the shared grammar, with Forge identity | planned | the [Verb grammar](../verb-grammar/proposal.md), which fixes the Verbs; `agent-tooling-fyxo` (ghw's issue Verbs) |
| ghw's side of those Verbs: a Forge identity whose credential is `gh`'s, an Actor ID marker people can see, Stand-in Labels named for what they record, a Verb that creates the project board, and each repo's move in one sitting | proposed | [ghw's proposal](issue-verbs-proposal.md), not yet ratified; `agent-tooling-fyxo.1` (scope ghw's move onto the grammar), and the Issues drafted from it, `agent-tooling-fyxo.2` to `agent-tooling-fyxo.23` |
| `triage-*` scripts replaced by ghw Verbs, then deleted | proposed | `agent-tooling-2340` |

### Known gaps

- Of the grammar's Verbs, `ghw` has built only `help`. `orient` and every
  `issue` and `tracker` Verb exit 2, naming the Issue that builds them;
  `ghw help` lists them by Issue (`agent-tooling-fyxo`, ghw's issue Verbs
  on the shared grammar). Until then the `ghw-*` executables do the work.
- The `ghw-*` Verbs do not yet meet the lexicon's rules for a Verb: each
  is its own executable, and some name the operation after the repo
  (`ghw-label-sync`, `ghw-issue-edit`, `ghw-issue-link`), so a Permission
  rule cannot tell their cases apart. The issue, label, and board Verbs
  are rebuilt under `agent-tooling-fyxo` (ghw's issue Verbs on the shared
  grammar), and the pull-request Verbs under `agent-tooling-u21p` (the git
  and pull-request Verbs meet the lexicon's rules for a Verb).
- `ghw-issue-close` cannot carry a Close Reason: every close is recorded
  as completed, whatever the repo's Tracker Schema declares
  (`agent-tooling-u9n.22`), and no Verb sets or removes the label that
  records the Close Reason, so only the close comment carries it
  (`agent-tooling-fyxo.14`, ghw's close and reopen carry the Close
  Reason).
- Unattended triage cannot run in a repo whose project or local settings
  grant ghw write Verbs; no mechanism isolates the pass from those grants
  (`agent-tooling-ys3`).
- The triage bootstrap (`DEPLOYMENT.md` §6) creates the ledger issue with
  raw `gh issue create` instead of a Verb (`agent-tooling-2340.4`). The
  ledger is a `meta` issue classified like any other; which `area:` label
  it takes is not decided (`agent-tooling-2340.5`).
- `ghw-board-sync`'s write path, including `new` and `migrate`, has never
  run against the live GitHub API; it is verified by schema introspection
  and unit tests only (`agent-tooling-2ul`).
- The live project boards, this repo's included, still carry the options
  they were set up with, not their repos' Tracker Schemas, until
  `ghw-board-sync` migrates them (`agent-tooling-u9n.26`).
- `triage-timeline` reports only the pull requests GitHub links as closing
  an issue; a PR that names it only by a `Lands:` or `Advances:` trailer is
  not reported (`agent-tooling-m1sl`).
- No triage script reads comments, so a claim recorded as a comment is
  invisible to a pass that has only the scripts (`agent-tooling-wtxg`).
- The `triage-*` Status row describes scripts bundled under
  `skills/triage-issues/reference/` and invoked by path, not `cli/` Wrappers
  on PATH (`agent-tooling-buqr`).
- The six `triage-*` reference scripts run the first `python3` on PATH
  rather than the system interpreter the Wrappers pin (`agent-tooling-15u`).
- The `ghw-*` Verbs still exit the earlier seven-code taxonomy, not the
  six-code Exit-code contract (`agent-tooling-cjvo.2`).
- The six `triage-*` reference scripts exit `0`, `1`, and `2` only, not
  the six-code Exit-code contract (`agent-tooling-cjvo.7`).
- The six `triage-*` scripts read the `TRIAGE.md` profile, not the repo's
  Tracker Schema, and work to eight board `Status` options where the
  default Issue State Diagram has six open states and one closed one:
  `triage-apply-sync` writes Done or Rejected to a closed issue and sends a
  reopened one to Needs Scope whatever the diagram says. So the scripts
  do not work on a board whose
  `Status` options follow a schema without Done and Rejected: one made by
  `ghw-board-sync new`, or one `migrate` has brought to the shipped
  default (`agent-tooling-2340.3`, `agent-tooling-2340.4`).
- No `triage-*` script comments on an issue or adds the `human` label, so
  an unattended pass lists its findings in the ledger instead of putting
  each on the affected issue (`agent-tooling-u9n.13`).
- No `triage-*` script returns an issue's body or comments, or the
  ledger's current body, so an unattended pass cannot judge a bar that
  depends on what an issue says, read an earlier finding or a person's
  answer, or carry a finding forward (`agent-tooling-u9n.14`).
- No triage pass has run end to end with real writes; the scripts were
  validated with live reads and dry-run writes (`agent-tooling-8y73`).
- `triage-timeline` reads only the first 100 timeline events of an issue, so
  without `--since` a busy issue reports activity that is not its latest
  (`agent-tooling-oj8w`).
- In a repo with no linked board an open Issue State is one label ghw owns,
  and no Verb creates, sets, swaps, or reads it yet: `ghw-label-sync` keeps a
  label named for an Issue State but never creates one, and
  `ghw-issue-create` and `ghw-issue-edit` take one by name like any
  declared label and do not hold an Issue to one. So ghw records no state
  there beyond open and closed (`agent-tooling-fyxo.5`, ghw's tracker
  Verbs create the Stand-in Labels; `agent-tooling-fyxo.13`, ghw's claim,
  release, and move set the state).
- The Tracker Schema says a label that carries a kind, a priority, an open
  state, or a Close Reason is ghw's own, set only through the Verb for
  that value. `ghw-issue-create` and `ghw-issue-edit` still take Kind
  Labels, priority labels, and labels named for an Issue State by name
  (`agent-tooling-fyxo.11`, ghw's filing sets kind, priority, and state
  itself; `agent-tooling-fyxo.15`, ghw's edit and label Verbs).
- `ghw-issue-create` and `ghw-issue-edit` match label names exactly, so a
  live `Human` refuses `human`, though GitHub and `ghw-label-sync` treat
  them as one label (`agent-tooling-uln8`).
