---
status: wip
---

# ghw's issue and tracker Verbs on the shared grammar: proposal

This document captures state as of 2027-01-01. For current state, see
[index.md](index.md) and [design.md](design.md).

Nothing here is built. While its status is `wip` this proposal is revised
in place, and its history is in git. It is the scoping of
`agent-tooling-fyxo` (move ghw's issue Verbs onto the shared grammar, with
Forge identity), written under `agent-tooling-fyxo.1` (scope that move).
Capitalized terms are defined in [`LEXICON.md`](../../../LEXICON.md).

The contract it builds to is the
[Verb grammar proposal](../verb-grammar/proposal.md): the Verb names, the
usage lines, the rules on arguments and flags, the help form, and how a
Wrapper may differ are fixed there and not repeated here. This document
says only what the grammar leaves to GitHub: who ghw acts as, where each
value is recorded, which requests each Verb makes, what the
[2026-12-31 paper checks](../verb-grammar/2026-12-31-paper-checks.md)
handed over, and how consumers move. Three changes to the grammar itself
are needed; they are made in the grammar proposal in the same change and
listed under [Changes to the grammar](#changes-to-the-grammar).

## What is the maintainer's to decide

Each is written up where the link points, with a recommendation the rest
of this document and the Issues filed from it assume. None is ratified.

1. **Where a Forge identity's credential comes from:** `gh`'s own
   credential store, looked up by login, with only the name and login in
   ghw's Machine Config ([Forge identity](#forge-identity)).
2. **The Actor ID marker is visible to people,** as one signature line,
   beside the hidden part ghw reads ([The Actor ID marker](#the-actor-id-marker)).
3. **GitHub's issue types, issue fields, and issue statuses are not
   used.** Kind stays a Stand-in Label, priority and state stay on the
   board or in Stand-in Labels ([Where each value is recorded](#where-each-value-is-recorded)).
4. **Stand-in Labels are named `<what>:<token>`** (`kind:bug`,
   `priority:p1`, `state:needs-triage`, `closed:duplicate`), and
   `tracker apply` renames today's bare labels to them
   ([Stand-in Label names](#stand-in-label-names)).
5. **A repo has at most one linked project board** as far as ghw is
   concerned; with several, the Verbs that need the board refuse
   ([The board](#the-board)).
6. **The three changes to the grammar** ([Changes to the grammar](#changes-to-the-grammar)).
7. **The old executables stay installed until every consumer's rules are
   regenerated,** and are deleted by a later change
   ([Rollout](#rollout)).

## What was checked live

A read-only check ran against GitHub's API on 2027-01-01 with `gh`
2.101.0: reads and GraphQL schema introspection only, no write. It
settles most of what the paper checks left open. "Schema" below means the
mutation or field is in the live schema or the REST reference and was not
exercised.

| Paper-check item | Finding | How it is known |
|---|---|---|
| Issue types | This repo's owner is an organization with three types (Task, Bug, Feature), none set on any Issue. Types are defined per owner by an organization administrator, 25 at most, and set on an Issue with push access. Generally available to personal accounts since 2026-11-11 | live read; changelog |
| The priority field | "Issue fields" are per owner too. This owner has four, among them a `Priority` whose options are Urgent, High, Medium, Low. It is not the board's `Priority` | live read |
| Issue statuses | Public preview since 2026-11-23. A fixed set per owner (eight here), with no mutation to change the set. Setting one closes or reopens the Issue. A project can sync its `Status` with it by option name, two-way, off by default; a linked pull request or an assignee moves the status on its own | live read; docs |
| Native duplicate | `closeIssue` takes `stateReason: DUPLICATE` and `duplicateIssueId` in one request; REST takes `state_reason=duplicate` with `duplicate_issue_id`. `unmarkIssueAsDuplicate` undoes the link | schema |
| Native relates-to | Generally available since 2026-09-25: `addRelatesTo`, `removeRelatesTo`, and REST routes. 50 links per type | schema; live read of the list route |
| Removing a blocked-by link | `removeBlockedBy` and a REST `DELETE` route exist, since 2025 | schema |
| Silent drops | REST drops labels, assignees, milestone, and type without push access, on create and on update, and says nothing | docs |
| Deleting an Issue | GraphQL `deleteIssue` only. An administrator of an organization that has enabled deletion, or the owning personal account. `Issue.viewerCanDelete` says whether the caller may | schema; docs |
| Search rate limit | REST search is 30 requests a minute. GraphQL `search` costs one point of the 5,000-point GraphQL budget and leaves the REST bucket alone | live read |
| Comment IDs | A number, on a route with no Issue number. The comment carries `issue_url`, whose last segment is the Issue number. IDs rise with creation time across all 83 comments in this repo | live read |
| One number series | An Issue read of a pull request's number returns an object with a `pull_request` key | live read |
| Hidden markers | An HTML comment in a body comes back verbatim from REST and GraphQL. GitHub keeps a body's edit history | live read on a public repo; schema |
| A token per identity | `gh auth token --user <login>` prints a stored account's token without switching the active account, and `GH_TOKEN` overrides the stored credential for one invocation. This machine has one account logged in | `gh` help; live read |
| Two meanings of "board" | "Repository boards", in preview: a board layout of a repo's saved issue views, grouped by issue status. Not a project | changelog |

What only a write can show is under
[What the live smoke check must settle](#what-the-live-smoke-check-must-settle).

## Forge identity

Every ghw Verb in the grammar takes `<repo> <identity>`
([ADR 0018](../../adr/0018-every-forge-operation-names-its-forge-identity.md),
every forge operation names its Forge identity). The pull-request Verbs
are outside this work and keep acting as whatever account `gh` is logged
in as, until their own epic (`agent-tooling-u21p`).

- **The identity list** is `identities.toml` in ghw's subdirectory of the
  Machine Config Directory (`~/.config/agent-tooling/ghw/` by default,
  through `lib/paths.py`). One table per identity, named by the identity:

  ```toml
  [agent]
  login = "some-machine-account"

  [me]
  login = "the-persons-own-login"
  ```

  A name is lowercase letters, digits, and hyphens, so it has one
  spelling in a command and a Permission rule can pin it. `login` is the
  only required key. `host` is optional, for a GitHub Enterprise host, and
  defaults to `github.com`. The file holds no policy: which identities an
  agent may use in which repo is a Permission rule.
- **The credential is `gh`'s.** ghw asks `gh auth token --hostname <host>
  --user <login>` for the account's token and passes it to each `gh` call
  it makes as `GH_TOKEN` in that call's environment. It never switches
  the active account, and never prints or stores the token. Registering an
  identity is therefore two acts by the person: `gh auth login` as that
  account, and a table in `identities.toml`. No Verb does either.
- **Agents can neither read nor write the file.** Deny rules cover the
  directory for Read and Edit and for shell reads, deployed at the user
  level as fjw's are (a deny rule only narrows). They raise the bar and
  are not a wall, as the fjw design says of its own. `gh auth token` gets
  a user-level deny rule as well, since it is the other way to the
  credential.
- **What a failure says.** A name that is not in the file exits `3` and
  lists the names that are registered, so a mistyped one can be fixed;
  nothing else from the file is ever printed. A missing or unreadable
  file, and a login `gh` holds no credential for, exit `1`: the machine
  needs setting up, and the message names
  `skills/setup-issue-tracker/github.md` and says registration is the
  person's.
- **`orient` before an identity exists.** Setup's first step on GitHub
  becomes the owner's: register at least the person's own account. Then
  `ghw orient <repo> <identity>` runs as before. An agent never reads the
  file to find a name: the repo's `CLAUDE.md` and its Permission rules
  name the identities it may use. `ghw help` states this, since help
  takes no `<where>`.
- **What `orient` adds for an identity:** its name, its login, and the
  access GitHub gives it on the repo (`viewerPermission`), so that an
  identity too weak for a write is known before the write.

Rejected: a token in the file, as fjw has (a second secret at rest, and
rotation in two places); a GitHub App per identity (an installation and a
key to manage for what is one person's machine); a default identity, or
one from the environment (ADR 0018 rejects both).

## The Actor ID marker

The maintainer ruled on 2027-01-01 (`agent-tooling-u9n.28`, how a forge
write with no text carries the Actor ID) that a write with nowhere to put
text is left unmarked: a label, a link, a board field, a kind, a
priority, a parent, a title. A write that leaves a comment or a
description carries the Actor ID. This section says how.

- **Form.** The marker is the last line of the comment or description: an
  HTML comment that ghw reads, holding `name=value` pairs. Above it, one
  visible line says in words that an agent session wrote this and gives
  its Actor ID, because under a person's own account the marker is the
  only thing that tells the person's own writing from an agent's, and a
  hidden one tells nobody who is reading the Issue. ghw reads only the
  hidden part, and only as the last line, so a quoted copy is never taken
  for a marker.
- **What it holds:** the Actor ID; the Verb that wrote it; that Verb's
  closed-set value where it has one (the state a claim, release, move,
  reopen, or request names; the Close Reason; the other Issue of a
  duplicate or supersede); a key for re-runs (below); and, after an edit,
  the Actor ID of the last editor beside the author's.
- **What reads it.** The ownership check reads who filed an Issue and who
  holds its claim. `issue comment edit` and `delete` read who wrote a
  comment and refuse one written for another Verb. A re-run reads the key.
- **`issue edit body` keeps the filer.** ghw reads the description, takes
  the marker off, and writes the new text with the same filer and the
  editor added. A description with no marker was filed outside ghw, and an
  edit adds one that names the editor only.
- **One form for both forges.** fjw writes the same marker, so the code
  that writes and reads it is shared code, and its exact syntax is fixed
  where that code is built ([What ghw needs from shared code](#what-ghw-needs-from-shared-code)).

The marker is text on a forge and anyone can write one. The grammar
already says the ownership check is a guard against mistakes and not a
security boundary.

## Where each value is recorded

[ADR 0033](../../adr/0033-a-wrapper-set-label-records-what-a-tracker-has-no-field-for.md)
(a Wrapper-set label records what a tracker has no field for) and the
[use-issues design](../use-issues/design.md#where-an-issue-state-is-recorded)
fix the rule. On GitHub it comes to this:

| Value | A project board is linked | No board |
|---|---|---|
| Open Issue State | the board's `Status` option | a `state:` Stand-in Label |
| Closed | GitHub's own closed, and the board's `Status` set to the schema's closed state | GitHub's own closed; no state label |
| Close Reason | a `closed:` Stand-in Label, and GitHub's nearest close reason | the same |
| Issue Priority | the board's `Priority` option | a `priority:` Stand-in Label |
| Issue Kind | a `kind:` Stand-in Label | the same |
| Waiting on a person | the `human` Stand-in Label | the same |

GitHub's nearest close reason: `done` is `completed`; `rejected` and
`superseded` are `not_planned`; `duplicate` is `duplicate`, set only by
`issue duplicate` and `issue merge`, with the other Issue.

**Issue types, issue fields, and issue statuses are not used,** though
this repo's owner has all three. The lexicon allows a Stand-in Label only
where the tracker has no field that can hold the value, and none of the
three can:

- Each is defined per owner, not per repo. A repo's Tracker Schema is its
  own, and two repos of one owner may declare different kinds. This
  owner's types are Task, Bug, and Feature, and this repo's schema also
  declares chore, decision, and epic; its issue-field `Priority` is
  Urgent to Low, and the schema's is P0 to P4.
- Defining a type or a field takes an organization administrator and
  changes every repo of the owner, so `tracker apply`, which acts on one
  repo, cannot make the owner's set match the schema.
- Issue statuses are a fixed set, in preview. Setting one closes or
  reopens the Issue, and GitHub moves it on its own when a pull request
  is linked or someone is assigned.

So ghw neither reads nor sets them. Setup leaves a board's status sync
off, which is GitHub's default; with it on, GitHub would move `Status`
outside ghw, which the reads report like any other outside change
([Issues changed outside ghw](#issues-changed-outside-ghw)). If GitHub
later lets a repo define its own types or statuses, the question is
reopened, with an ADR.

Rejected: setting the owner's type of the same name beside the kind
label, as the close reason is mirrored (a second write that is silently
dropped without push access, for a filter in GitHub's interface that
covers half the kinds).

### Stand-in Label names

A Stand-in Label is named `<what>:<token>`, where the token is the
Tracker Schema name's token by the grammar's rule: `kind:bug`,
`priority:p1`, `state:needs-triage`, `closed:duplicate`. The waiting mark
is `human`, which the grammar fixes.

- The prefix keeps a Stand-in Label apart from every declared label and
  from GitHub's stock labels: a bare `duplicate` already exists on most
  repos and is put on open Issues by people.
- ghw can tell its own labels by name alone, so `issue label add` and
  `remove` refuse them without reading the schema.
- A Label Axis the schema declares under one of the four prefixes is a
  problem in the Tracker Schema, which `orient` and `tracker plan` report.

Repos set up with today's ghw carry bare Kind Labels (`bug`), bare
priority labels (`P1`), and sometimes a label named for a state.
`tracker apply` renames each to its new name where the new one does not
exist yet. GitHub keeps a renamed label on every Issue that carries it,
so no Issue loses its kind or priority, and the change is one request per
label.

Rejected: bare names for kind and priority only (two naming rules, and
`bug` still reads as a label anyone may add); the schema's name with its
spaces and capitals (`state:Needs Triage`), since a label has then a
second spelling beside the token.

### The board

"The board" is the one open Projects v2 board linked to the repo. GitHub
is adding a second thing it calls a board (a layout of saved issue views,
grouped by issue status); ghw's help says "project board" at first
mention and never means that one.

- **Which board.** With exactly one open linked board, that is the board.
  With none, the repo records state and priority in Stand-in Labels. With
  several, `orient` reports them and every Verb that needs the board
  refuses (exit `4`) until the owner unlinks or closes the others. No
  local file chooses: the new Verbs do not read `TRIAGE.md`, and the
  `--project` override goes. Where a repo with several boards records its
  choice is `agent-tooling-2340.5` (give the triage digest's issue number
  and the board choice a home once `TRIAGE.md` is gone).
- **Fields the schema does not describe.** `Size` and `Last Triaged` stay
  ghw's own, as today. Any other field on the board is left alone and
  listed by `tracker plan` as not described.

### When there is no readable Tracker Schema

The ruling of 2026-11-25 stands
([How a Wrapper uses the schema](../use-issues/design.md#how-a-wrapper-uses-the-schema)).
Applied to Verbs that take a schema value: where the schema cannot be
read, a Verb that names a kind, a priority, a state, or a Close Reason
goes ahead when the tracker already has the place for that token (the
Stand-in Label exists, or the board has the option) and warns; otherwise
it refuses, since nothing on the tracker can record the value. A repo
with neither a Tracker Schema nor Stand-in Labels, a third party's for
one, therefore takes the reads, comments, title and description edits,
declared-label edits against the live registry, and links, and cannot be
filed into or have its state moved through ghw.

## What each Verb does on GitHub

ghw keeps calling `gh` (`gh api` for REST and GraphQL), now with the
identity's token. Three rules hold for every Verb.

- **One pre-read.** The GraphQL read that fetches `TRACKER.md` also
  returns the identity's access to the repo, so a Verb that sets a label,
  an assignee, or a field refuses (exit `4`) before writing when the
  identity has read access only. After a write that sets labels, ghw
  compares what GitHub returned with what it sent and fails if any was
  dropped.
- **An Issue is a number in `<repo>`.** Every Verb that takes an Issue
  refuses a pull request's number (exit `2`: the wrong kind of object),
  and so closes `agent-tooling-642` (whether ghw's issue Verbs act on
  pull request numbers). An Issue in another repo cannot be named: the
  identity and the rule are granted for one repo. Help says so.
- **Several requests, one call.** A Verb that makes more than one write
  posts its marked comment first (for `issue create`, the Issue itself),
  and every later step is one that can be repeated without harm. The
  marker's key is a digest of the Actor ID, the Verb, the Issue, and the
  file's content. A run that stops part way exits `5`, says which steps
  landed, and says to run the same call again; the re-run finds the
  comment by its key among the Issue's latest comments (for a filing,
  among the identity's latest Issues), skips it, and finishes the rest.
  So no Verb posts its comment twice, and a comment Verb run twice with
  the same file posts once.

| Verb | Requests, in order | What it guarantees and refuses |
|---|---|---|
| `orient` | one GraphQL read: schema file, access, labels, linked boards with fields and options | reports the schema with each value's token, where each value is recorded, the board and its conformance, the link types (`blocked-by`, `relates-to`), the identity, and the caller's Actor ID |
| `issue show` | one GraphQL read per call for the Issues named, with labels, board item, parent, sub-issues, both link types, assignees, and comments | the Issue as the grammar lists it, plus its assignees and a list of problems (below) |
| `issue list` | one GraphQL read per 100 Issues, each with its latest comments | filters by label on GitHub's side and by everything else in ghw; see [Claims](#claims) for what a claim costs |
| `issue search` | one GraphQL `search`, every line in it, bounded to `<repo>` and to Issues | titles, descriptions, and comments; at most 20 lines a call and 50 hits; refuses a line with a qualifier (`word:`), a quote, or a leading `-`; shows the matching lines of the title and description, and says when the match was only in a comment |
| `issue create` | look for an earlier run; create with the kind label, declared labels, and (no board) state and priority labels; (board) add the item, set `Status` and `Priority`; set the parent; add each blocker | refuses a missing required label, an undeclared label, a closed state; the description carries the filer's marker |
| `issue comment add` | look for an earlier run; post | carries the marker |
| `issue comment edit`, `delete` | read the comment; edit or delete | refuses a comment whose `issue_url` is not `<issue>`'s, one written for another Verb, and (without `any`) one the caller did not write |
| `issue claim` | read the Issue and its markers; post the claim; read again; set the state; assign | see [Claims](#claims) |
| `issue release` | post the note; set the state; unassign | only the caller's own claim; `any release` ends another's |
| `issue move` | post the note; set the state | `Status` on the board, or a swap of the state label in one request that replaces the Issue's label set |
| `issue edit title` | one update | unmarked |
| `issue edit body` | read; update with the marker kept | see the marker section |
| `issue edit kind`, `priority` | a label swap, or the board's `Priority` | unmarked |
| `issue label add`, `remove` | one request | refuses a Stand-in Label; `add` refuses an undeclared one |
| `issue link add`, `remove` | one request | `blocked-by` and `relates-to`; refuses a self-link; 50 links per type is GitHub's limit |
| `issue parent set`, `clear` | one request | sub-issues: one parent, 100 children, eight levels, same owner |
| `issue parent create` | as `issue create`; then one request per child | the key makes a re-run reuse the parent it filed |
| `issue close` | post the reason; set the `closed:` label and (no board) remove the state label; close with the nearest reason; (board) set `Status` to the closed state | refuses `duplicate` and `superseded` where the schema declares them; on an Issue closed outside ghw it records the Close Reason and the reason |
| `issue reopen` | post the reason; reopen; remove the `closed:` label; undo a duplicate mark; set the state | more authority than a close is the rule set's to give, not the Verb's |
| `issue duplicate` | post the reason; close as `DUPLICATE` with the canonical Issue; label; board | the link is GitHub's own |
| `issue supersede` | post the reason naming the successor; close as `not_planned`; label; board | GitHub has no such link, so the comment is the link |
| `issue merge` | rewrite the survivor's description; `issue duplicate`'s steps for each other Issue, with a reason ghw writes | checks every Issue it touches |
| `issue human-input request` | post the note; add `human`; set the state | the note ends the caller's claim if it holds one, and never another's |
| `issue human-input clear` | one request | unmarked |
| `issue delete` | one GraphQL mutation | refuses (exit `4`) when GitHub says the identity may not delete, and says who can |
| `tracker plan`, `apply`, `prune`, `board create` | see [The tracker Verbs](#the-tracker-verbs) | |

Each `issue any` twin is built with its default Verb: the same code with
the ownership check off and the warning on.

No Verb posts more than one comment to an Issue it changes, so a person
watching an Issue gets one notification per reason-carrying act. That a
label, a board field, or an edited comment notifies nobody is GitHub's
documented silence, not a tested fact.

### Claims

A claim is a comment that carries the claimer's Actor ID
(`docs/projects/use-issues/2026-11-13-proposal.md`, "Claims, ready, and
assignee on a forge").

- **Who holds an Issue.** An open Issue is held by the author of the
  earliest claim that follows its latest claim-ending comment: a release,
  a request for a person's input by the holder, a close, or a reopen. A
  release does not delete the claim; it is a comment that ends it, so the
  log stays whole.
- **A claim is not atomic, so ghw checks twice.** It refuses (exit `2`)
  when another Actor already holds the Issue, posts the claim, then reads
  again. If another Actor's claim got in first, the caller's claim holds
  nothing, and ghw says so and exits `2`; its comment stays in the log
  and is ended by the holder's release like every claim before it. Two
  sessions that share an Actor ID cannot be told apart, here as on Beads.
- **A claim never expires.** `issue show` and `issue list` give the
  holder and since when, so a stale one can be seen, and
  `issue any release` ends it. Help says all of this.
- **What listing costs.** `issue list` asks for each Issue's 30 latest
  comments in the same request that lists it, and looks further back only
  for an Issue that has more comments and no claim or claim-ending marker
  among those 30. A list of 100 Issues is one request of about 31 points
  out of 5,000 an hour. `--claimed=` and `--ready=yes` therefore cost no
  request per Issue in the ordinary case.
- **Assignees are routing** and hold nothing, as the use-issues proposal
  decided. ghw reports them in `issue show` and `issue list`, and
  `issue claim` warns when the Issue is assigned to an account other than
  the identity's, because a person claims by assigning themselves and the
  agent should see that before it starts. A claim assigns the identity's
  account only when nobody is assigned, records in its marker that it did,
  and the release that ends it unassigns only then. Ready work ignores
  assignees, as on every platform.

Rejected: a `claimed` Stand-in Label as an index (ADR 0033 gives Stand-in
Labels to the schema's values and the waiting mark, and the comment read
is cheap enough); deleting the claim comment on release (it destroys the
log); treating an assignee as a holder (a person may be assigned for
months without advancing anything).

### Issues changed outside ghw

A person, or a merged pull request, can close an Issue or change a label.
ghw's reads never guess. Each Issue in `issue show` and `issue list`
carries a `problems` list, empty when all is well:

| What ghw finds | What it reports |
|---|---|
| open, no state recorded | state null; "no state recorded" |
| open, two state labels | state null; both named |
| open, with a `closed:` label | the state as recorded; "carries a Close Reason while open" |
| closed, no `closed:` label | Close Reason null; GitHub's own reason beside it |
| closed, with a state label, or a board `Status` that is an open state | "recorded as open while closed" |
| two kind or two priority labels, or none | the value null; the labels named |
| on the board with a `Status` or `Priority` the schema does not declare | the option's name; "not declared" |

A Verb that sets a value repairs it: a state swap leaves exactly one
state label, and `issue close` on an Issue already closed records the
Close Reason, as the grammar says. A filter for Issues with problems is
not in the grammar; a triage pass reads the rows, and whether it needs a
filter is `agent-tooling-2340.1`'s to say (a ghw Verb that lists every
Issue with its triage fields).

## The tracker Verbs

`tracker plan`, `tracker apply`, and `tracker prune` take over from
`ghw-label-sync` and `ghw-board-sync`, and keep their rules: the schema
is read from the default branch, destructive changes need every section
they derive from complete, and a board's options are changed only in ways
that keep each item's value
([design.md](design.md#schema-sync-bootstrap-grade-declarative)).

- **`tracker plan <where>`** reports every difference: labels to create,
  rename, recolour, and delete; Stand-in Labels likewise; on a board, its
  fields and options; Issues whose state or priority is recorded in the
  place the repo no longer uses; and what `prune` would refuse on. With
  `--schema-ref=<branch>` it reads `TRACKER.md` from that branch, so an
  owner sees what a change to the schema would do before merging it.
  `apply` and `prune` read the default branch only.
- **`tracker apply <where>`** makes the changes that remove nothing. It
  creates and updates declared labels and Stand-in Labels (`human`
  included), renames today's bare labels, and, where a board is linked,
  adds its missing fields and options. Where a board is linked and Issues
  still carry `state:` or `priority:` labels, it puts each Issue on the
  board with those values. **It never creates a board.**
- **`tracker board create <where>`** creates the project board the schema
  asks for and links it, as `ghw-board-sync new` does today. It is a Verb
  of its own because it changes where the repo records state and
  priority, which an owner chooses, and `tracker apply` must stay safe to
  run on a repo that wants no board. It refuses when a board is linked.
  `tracker apply` then carries the Issues over.
- **`tracker prune <where>`** makes the destructive changes `plan`
  listed: it deletes undeclared labels, deletes `state:` and `priority:`
  labels on a repo whose board now holds those values, and removes
  undeclared board options.
  - **Nothing is lost first.** It deletes a Stand-in Label only when every
    Issue that carries it has the same value on the board, and removes an
    option only when no item holds it.
  - **Where a removed option's Issues go** is not an argument. A closed
    Issue on a removed option moves to the schema's closed state, by
    today's rule. Every other item must be moved before the prune, with
    `issue any move` or `issue any edit priority`; `prune` refuses (exit
    `4`) while any is left, naming each Issue and the call that moves it.
    A draft or a pull request on a removed option is a person's to move.
    Today's `--move` flag goes: the grammar allows no flag that says
    where a Verb writes.
  - **One approval covers labels and options,** where today they are two
    modes. `tracker plan` shows both before anyone approves, and both are
    destructions that a rule set puts under `ask`.

Rejected: a `<part>` positional on `prune` (`labels` or `options`), since
an agent would have to know which of them a platform has, which the group
exists to hide; a flag on `apply` that creates a board (a flag that adds
a step); `prune` moving open Issues to the Entry State (it would move
work backwards without anyone judging the move).

## Changes to the grammar

Made in the [grammar proposal](../verb-grammar/proposal.md) in the same
change as this document, and to be ratified like the rest of it:

1. **A new Verb, `tracker board create <where>`,** graded a change. bdw
   and fjw omit it: neither platform has a board.
2. **`tracker apply` no longer creates a missing board.**
3. **`tracker plan` takes `--schema-ref=<branch>`.** bdw refuses it: it
   reads the `TRACKER.md` of the workspace it stands in, which is already
   the unmerged one.

The grammar's sentence that left the `tracker` arguments to the Wrapper
that needs them now states these. Its table of platform differences has
ghw's cells brought to what was checked live: `relates-to` is confirmed,
search is GraphQL's and is not bound by the 30-a-minute limit, and a
release ends a claim with a comment.

The grammar's paragraph on the marker still says every write carries it.
Bringing it, ADR 0018, and the lexicon to the ruling is
`agent-tooling-u9n.28`'s, not this document's.

## What ghw needs from shared code

`agent-tooling-u9n.29` (the shared Verb table, its test, the token
function, and the argument parser) lands on `main` before ghw is built.
ghw also needs these from code that more than one Wrapper uses, which
that Issue does not list; they are recorded on it for the tech lead
session to route:

- **The command tree's dispatch and its help:** walking the keywords to a
  Verb, the usage error for a Verb Group run alone, the message for an
  unknown word with the close ones, the refusal of `--help` and of a flag
  before the Verb, the page for a Verb a platform omits, and the lookup of
  a help page by its words. All three Wrappers need the same.
- **The Actor ID marker:** writing and reading it, and the key. ghw and
  fjw must agree on it to the character.
- **Whose Issue it is:** working out the holder from a list of comments
  and their markers, and whether an Actor ID is the fallback that sessions
  share (`lib/actor.py` cannot say today). ghw and fjw share it.
- **A reader for the TOML subset with tables,** which `lib/git/roster.py`
  has and says to extract once a third reader appears. ghw's identity
  list is a fourth, and fjw's will be a fifth.

## Rollout

- **Side by side.** `ghw` (one command) is built beside the `ghw-*`
  executables on `integrate/grammar-ghw`. The new Verbs exit by the
  six-code [Exit-code contract](../../index.md#exit-code-contract) from
  the start, which is what `agent-tooling-cjvo.2` (migrate the ghw Verbs
  to the six-code contract) asks of the issue, label, and board Verbs.
- **A canonical rule set** ships as `skills/use-github/rules.json`, in
  the shape of `skills/use-bd/rules.json`, with the repo and the identity
  as placeholders a consumer fills in, and a test that every Verb help
  lists is placed by it. Its tiers, to be reviewed where it is built:
  allowed are help, `orient`, the reads, `issue create`,
  `issue comment add`, the claim, release, and move, the edits and labels
  of the caller's own Issues, non-blocking links, `issue close` with
  `done`, `issue duplicate`, `issue supersede`, the waiting mark, and
  `tracker plan`; asked are every `issue any` Verb, `issue reopen`,
  `issue delete`, `issue merge`, the comment edit and delete, a blocking
  link, `issue close` with any other reason, and `tracker apply`,
  `prune`, and `board create`.
- **The platform's change to `main`** carries the Verbs, the rule set,
  the skills' spellings (`use-github`'s issue text becomes a pointer to
  help; `create-issue`, `work-issue`, `triage-issues`, and
  `skills/setup-issue-tracker/github.md` name the new Verbs), and the ghw
  project's docs rewritten as living docs. The old issue, label, board,
  and orient executables stay installed and print one line on stderr that
  names the new spelling.
- **Before that change, a live smoke check** on a throwaway repo that the
  maintainer creates.
- **After it, per consumer:** a session in each repo that grants `ghw-*`
  regenerates its rules from the rule set, and the owner registers its
  identities. Which repos those are is the maintainer's to list.
- **Last, the old executables are deleted,** once no consumer's rules
  name them. `ghw-pr-*` stay as they are.
- **The triage scripts are untouched.** They have their own library and
  keep reading `TRIAGE.md`; `agent-tooling-2340` replaces them.
- **This repo's own project board** still carries `Done` and `Rejected`
  (`agent-tooling-u9n.26`, migrate the live boards). `tracker apply` and
  `prune` are how that migration runs once they exist.

## The Issues this becomes

Filed under `agent-tooling-fyxo`, in the order they are to be done. Each
is one session's work and lands as one change into
`integrate/grammar-ghw`, except the last, which lands on `main` after the
platform's change.

| Order | Issue | Outcome |
|---|---|---|
| 1 | `agent-tooling-fyxo.2` | `ghw` runs as one command with `help`, and refuses what the grammar refuses |
| 2 | `agent-tooling-fyxo.3` | Every `ghw` call acts as a named Forge identity from Machine Config |
| 3 | `agent-tooling-fyxo.4` | `ghw orient` reports the schema's tokens, where each value is recorded, the board, the identity, and the Actor ID |
| 4 | `agent-tooling-fyxo.5` | `ghw tracker plan` and `apply` bring a repo's labels and Stand-in Labels to its Tracker Schema |
| 5 | `agent-tooling-fyxo.6` | `ghw tracker apply` and `tracker board create` bring the project board to the schema and carry state and priority onto it |
| 6 | `agent-tooling-fyxo.7` | `ghw tracker prune` removes what the schema does not declare, and only once nothing is lost |
| 7 | `agent-tooling-fyxo.8` | `ghw issue show` returns an Issue whole, with its claim and its problems |
| 8 | `agent-tooling-fyxo.9` | `ghw issue list` enumerates by every filter, ready work included |
| 9 | `agent-tooling-fyxo.10` | `ghw issue search` finds Issues by words from a file |
| 10 | `agent-tooling-fyxo.11` | `ghw issue create` files with kind, priority, and state in one call that is safe to run again |
| 11 | `agent-tooling-fyxo.12` | `ghw issue comment add`, `edit`, and `delete` |
| 12 | `agent-tooling-fyxo.13` | `ghw issue claim`, `release`, and `move` |
| 13 | `agent-tooling-fyxo.14` | `ghw issue close` and `reopen` carry the Close Reason |
| 14 | `agent-tooling-fyxo.15` | `ghw issue edit` and `issue label` |
| 15 | `agent-tooling-fyxo.16` | `ghw issue link` and `issue parent` |
| 16 | `agent-tooling-fyxo.17` | `ghw issue duplicate`, `supersede`, and `merge` |
| 17 | `agent-tooling-fyxo.18` | `ghw issue human-input` and `issue delete` |
| 18 | `agent-tooling-fyxo.19` | A canonical Permission rule set for ghw ships with `use-github` |
| 19 | `agent-tooling-fyxo.20` | The skills and the ghw docs name the new Verbs, and the old executables say so |
| 20 | `agent-tooling-fyxo.21` | The new Verbs pass a live smoke check on a throwaway repo |
| 21 | `agent-tooling-fyxo.22` | The old issue, label, board, and orient executables are deleted |

`agent-tooling-u9n.22` (make ghw filing set priority and the entry state,
and closing carry the Close Reason) stays open under the epic as the bug
it is. Its three open questions are answered above, and it is closed by
checking its criteria once `agent-tooling-fyxo.11` and
`agent-tooling-fyxo.14` have landed.

## What the live smoke check must settle

Nothing here has been written to GitHub. Beside running every Verb once,
the smoke check answers what only a write shows:

- whether GitHub accepts a close as `duplicate` with no other Issue, and
  whether reopening clears the duplicate mark (ghw undoes it either way);
- that a label write under an identity with read access is dropped
  silently, and what a board-field write without the `project` scope
  returns;
- that a read straight after a write is current, which the second read
  of a claim depends on;
- that `gh auth token --user` works for a second account from a
  background session, with the first account left active;
- that a label rename keeps the label on its Issues, and that a board
  keeps its items' values through `tracker apply`
  (`agent-tooling-2ul`, verify `ghw-board-sync`'s write path against the
  live API, asks the same of today's Verbs);
- whether an edited comment, a label, or a board field notifies anyone.

## Alternatives ruled out

Beside the ones under each section:

- **Calling GitHub's API directly instead of through `gh`.** `gh` already
  holds the credentials and the transport, and ghw's failure
  classification is built on it.
- **A second claim mechanism for people** (an assignee counts as a
  claim). It was decided against in the use-issues proposal, and is
  restated under [Claims](#claims).
- **Building the new Verbs into the old executables.** The maintainer
  ruled on 2026-11-29 that filing and closing are rebuilt on the grammar
  and not patched first.
- **Deleting the old executables in the platform's change.** Every
  consumer's sessions would fail on their granted commands until their
  rules were regenerated.
