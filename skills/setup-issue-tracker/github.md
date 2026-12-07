# Setting up GitHub Issues

The GitHub mechanics of `setup-issue-tracker`, read when its plan reaches
a step on GitHub. The procedure, the plan, and the approval are the
skill's; this file says only how each step is done on GitHub today. Every
GitHub write goes through the installed `ghw-*` Verbs; `use-github` is
their operating manual.

## Before you start

- `gh` is authenticated with access to the repo, and the repo exists on
  GitHub. A project board needs the `project` scope on the token
  (`gh auth refresh -s project` adds it).
- Confirm the target with `gh repo view --json nameWithOwner -q
  .nameWithOwner` from the repo root, and use that `owner/repo` everywhere
  below.

## Forge identity, today

ghw has no Forge identities yet: every Verb acts as whatever account `gh`
is authenticated as, which is usually the owner's own, and there is no
Verb that registers an identity or grants a machine account access. That
is planned with ghw's issue Verbs on the shared grammar. Until then, say
in the plan that agents on this repo act under the owner's account, and
register nothing.

## Where priority and state are recorded

Ask the owner whether to link a project board. With a board, the Issue
Priority and the Issue State are board fields (`Priority` and `Status`).
Without one, priority is a label, one Issue Priority per Issue, and the
open Issue State is one label too, as the Tracker Schema says. That label
is ghw's: it creates the state labels from what the copy already declares
and sets them itself, so the owner designates nothing for it in the copy
and the plan creates no state labels. ghw does not do this yet, and until
it does a repo with no board records no state beyond open and closed: say
so in the plan. The label that records a Close Reason, with a board or
without, is ghw's in the same way and not built yet either.

The board follows the Tracker Schema on the default branch: its `Status`
options are exactly the copy's Issue States and its `Priority` options
exactly its Issue Priorities, in the copy's order and colours, beside
`Size` and `Last Triaged`. `ghw-board-sync` takes no file, so merge
`TRACKER.md` first, as for the labels. To change the board's states or
priorities later, change `TRACKER.md`, merge it, and sync again.

**No board yet.** Create and provision one in a single call:

```bash
ghw-board-sync <owner/repo> new
```

It creates the board, links it to the repo, and provisions every field.
It refuses if the repo already has a linked open board, and before
creating anything if the copy's states or priorities cannot be read.

**A board already exists.** Ask for its project number (the `2` in
`https://github.com/users/<owner>/projects/2`), then preview, show the
owner, and on approval apply:

```bash
ghw-board-sync <owner/repo> plan <project-number>
ghw-board-sync <owner/repo> apply <project-number>
```

It checks that the board is linked to this repo and refuses if not.
`apply` creates missing fields (a missing `Size` is reported, not
created) and adds, reorders, and recolours options, and removes nothing,
so no issue loses a value. Options the copy does not declare stay, and
the plan lists each with the issues on it and where each would move.
Removing them is `migrate`, which moves every issue first and is refused
while any has nowhere to go; the plan names those, and a `--move <field>
<option> <to>` gives one a target. That is the owner's call:

```bash
ghw-board-sync <owner/repo> plan <project-number> --move Priority P5 P4
ghw-board-sync <owner/repo> migrate <project-number> --move Priority P5 P4
```

Then, either way:

- Run `ghw-orient <owner/repo>` and confirm its `conformance` verdict has
  no `gaps`. A missing `Size` on an older board shows under
  `tolerated_gaps` and needs nothing. Options the copy does not declare
  are gaps until they are migrated off.
- Ask the owner to turn on the board's "Auto-add to project" workflow
  (Project settings, Workflows); the CLI cannot.

## Labels

On GitHub an Issue's kind is its Kind Label, a label named for one of the
copy's Issue Kinds; do not swap in GitHub's issue types. Without a board,
each Issue Priority is a label named for it too. Everything else is a
label the copy declares on an axis (the Area Labels, say) or on no axis
(`human`, say). Every label takes its description from its meaning and
its colour from the copy. GitHub refuses a description over 100
characters, so `ghw-label-sync` shortens a longer meaning to fit. A label
name must not hold a comma or start with `-`, since `gh` cannot pass
such a name whole; the sync warns about one and leaves it alone.

`ghw-label-sync` makes the repo's labels exactly what the Tracker Schema
on the default branch declares; it takes no file. So `TRACKER.md` is
merged first, then the labels follow. Preview, show the owner, and on
approval apply:

```bash
ghw-label-sync <owner/repo> plan
ghw-label-sync <owner/repo> apply-delete
```

Every label the schema does not declare is a deletion candidate, which is
how GitHub's stock labels go (stock `bug` matches the default's kind and is
updated, not deleted). The plan warns about deletions still attached to
open issues. `apply` creates and fixes drift but deletes nothing; setup
normally wants `apply-delete`. Where a part of `TRACKER.md` the labels come
from has a problem, the warnings name it, the plan lists no deletes and
says why under `delete_refused`, and `apply-delete` is refused (exit 4)
until it is fixed. A plan with nothing to create and a `delete_refused`
saying `TRACKER.md` is not found means it has not been merged to the
default branch yet: merge it first, then sync. A re-run converges to no
change. To change labels later, change `TRACKER.md`, merge it, and sync
again.

## Filing the backlog

Write each body to a file under `/tmp/claude/` with a unique name, then
file with `ghw-issue-create` (its arguments are in `use-github`). It takes
exactly one Kind Label, only labels the Tracker Schema declares, and a
label from every axis the schema says every Issue carries, all checked
against the labels just synced; without a board, the priority label goes
with them.
Relationships go in with `ghw-issue-link` once both ends exist.

Work the backlog plan marks as already done, if the owner wants it as
history, is filed first, oldest first so it takes the lowest numbers, and
closed at once with `ghw-issue-close`, which
needs a comment file; one staged comment ("Imported as already-resolved
history") serves every such close.

With a board, set both fields on each filed Issue; `ghw-board-set` adds
the issue to the board if it is not there yet, and an unset `Status` hides
an issue from the board's grouped views:

```bash
ghw-board-set <owner/repo> Priority <priority> <issue#>
ghw-board-set <owner/repo> Status "<Entry State>" <issue#>
```

Use the state the plan gives where it is later than the Entry State.
Closed history, if added to the board, gets the copy's closed state
(`Closed` in the default). `ghw-board-set` refuses a value the copy does
not declare.

## Retiring sources the repo owns

- A tracked file every item of which now has a verdict is removed with
  `git rm`, never shell `rm`, and committed through `gitw-commit`.
- A source-code TODO that became an Issue cites it as `TODO(#N)`, as
  `use-github` teaches. Offer that as its own commit, since it touches
  many files.

## The pointer in `CLAUDE.md`

Look for an existing `## Issue tracking & workflow` heading and rewrite
its body in place; create the section, or the file, if there is none:

```markdown
## Issue tracking & workflow

This project uses **GitHub Issues** for work tracking:
<https://github.com/OWNER/REPO/issues>. Its Tracker Schema is `TRACKER.md`
at the repo root. Priority lives on the
[project board](https://github.com/users/OWNER/projects/N), not on labels.

**Load the `use-github` skill before filing, labeling, or prioritizing an
issue, before writing a `TODO` comment, and before opening a PR.**
```

Without a board, the priority sentence becomes: "Priority is an issue
label, one of the Issue Priorities in `TRACKER.md`, exactly one per
issue."

## Verify

```bash
ghw-orient <owner/repo>
gh issue list --repo <owner/repo> --state all --limit 200
gh project item-list <number> --owner <owner> --limit 200
```

`ghw-orient` shows the labels, the linked board, and its conformance in
one read; its `tracker_schema` should show `readable: true` and no
warnings. The last line applies only with a board. If TODO comments were
converted, search the tree for any left without an issue number. Report
the counts: labels, open and closed issues filed, and board items.

## Recurring triage

A board from `ghw-board-sync` already has every field triage reads. The
triage scripts still write `Done` and `Rejected`, though, so they do not
work on a board whose `Status` follows a copy without those states, the
default included; say so in the plan if the owner wants triage. The
rest is `triage-issues`' own setup: its "Standing up triage in a repo"
section, and section 6 of `reference/DEPLOYMENT.md` in that skill's
directory for the `TRIAGE.md` profile and the digest issue. The opaque IDs
the profile needs all come from `ghw-orient`.
