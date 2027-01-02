---
status: wip
---

# ghw's issue and tracker Verbs on the shared grammar: proposal

This document captures state as of 2027-01-02. For current state, see
[index.md](index.md) and [design.md](design.md).

Nothing here is built, and nothing here is ratified. While its status is
`wip` this proposal is revised in place, and its history is in git. It is
the scoping of `agent-tooling-fyxo` (move ghw's issue Verbs onto the
shared grammar, with Forge identity), written under `agent-tooling-fyxo.1`
(scope that move). Capitalized terms are defined in
[`LEXICON.md`](../../../LEXICON.md).

The contract it builds to is the
[Verb grammar proposal](../verb-grammar/proposal.md): the Verb names, the
usage lines, the rules on arguments and flags, the help form, and how a
Wrapper may differ are fixed there and not repeated here. This document
says only what the grammar leaves to GitHub: who ghw acts as, where each
value is recorded, which requests each Verb makes, what the
[2026-12-31 paper checks](../verb-grammar/2026-12-31-paper-checks.md)
handed over, and how consumers move. It also proposes changes to the
grammar itself. None of those is made in the grammar's ratified text:
they are listed there under
[Proposed changes, not yet ratified](../verb-grammar/proposal.md#proposed-changes-not-yet-ratified)
and argued here under [Changes to the grammar](#changes-to-the-grammar).

## What is the maintainer's to decide

Each is written up where the link points, with a recommendation that the
rest of this document and the Issues filed from it assume.

1. **Where a Forge identity's credential comes from:** `gh`'s own
   credential store, looked up by login, with only the name and login in
   ghw's Machine Config ([Forge identity](#forge-identity)).
2. **The Actor ID marker is visible to people,** as one signature line,
   beside the hidden part ghw reads ([The Actor ID marker](#the-actor-id-marker)).
3. **GitHub's issue types, issue fields, and issue statuses are not
   used.** Kind stays a Stand-in Label, and priority and state stay on
   the board or in Stand-in Labels ([Where each value is recorded](#where-each-value-is-recorded)).
4. **Stand-in Labels are named `<what>:<token>`** (`kind:bug`,
   `priority:p1`, `state:needs-triage`, `close-reason:duplicate`), the
   form bdw's scoping proposed for Beads, and `tracker apply` renames
   today's bare labels to them ([Stand-in Label names](#stand-in-label-names)).
5. **A repo has at most one linked project board** as far as ghw is
   concerned; with several, the Verbs that need the board refuse
   ([The board](#the-board)).
6. **The changes to the grammar,** each ratified like the grammar itself
   ([Changes to the grammar](#changes-to-the-grammar)).
7. **What the rebuild drops:** filing into a repo that has no Tracker
   Schema, writing a board's `Size`, and choosing among several boards
   ([What the rebuild drops](#what-the-rebuild-drops)).
8. **A repo moves to the new Verbs in one sitting,** after which its
   rules grant the new Verbs and no longer the old executables. Those
   stay installed until every consumer has moved ([Rollout](#rollout)).
9. **The skills change with the Verbs,** not after every consumer has
   moved. The epic's criterion reads "every consumer's rules regenerated
   before use-github's issue text shrinks to a pointer". The tech lead
   session's brief for the run that builds the three Wrappers (a handoff
   file on the maintainer's machine, not in this repo) has each
   platform's change carry its skills. The two disagree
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
  only key. The host is `github.com`: a GitHub Enterprise host is not
  built, and a key for one is added when a consumer needs it. The file
  holds no policy: which identities an agent may use in which repo is a
  Permission rule.
- **The credential is `gh`'s.** ghw asks `gh auth token --user <login>`
  for the account's token and passes it to each `gh` call it makes as
  `GH_TOKEN` in that call's environment. It never switches the active
  account, and never prints or stores the token. Registering an identity
  is therefore two acts by the person: `gh auth login` as that account,
  and a table in `identities.toml`. No Verb does either.
- **What the account may do is the owner's to grant.** A machine account
  needs write access to the repo, and to the project board where the repo
  has one. Giving it that is the owner's act on GitHub, and setup
  (`skills/setup-issue-tracker/github.md`) says how.
- **Agents can neither read nor write the file.** Deny rules cover the
  directory for Read and Edit and for shell reads, deployed at the user
  level as fjw's are (a deny rule only narrows). The credential has more
  than one door, so `gh auth` is denied whole (`gh auth token`,
  `gh auth status --show-token`, `gh auth switch`, and the rest), and so
  are reads of `gh`'s own config directory, where the token sits on a
  machine without a keychain. Where there is a keychain, the system's
  own command for reading it is a third door, which setup names. These
  rules raise the bar and are not a wall, as the fjw design says of its
  own. They bind an agent's own
  calls, and not the `gh` that ghw runs.
- **What a failure says.** A name that is not in the file exits `3` and
  lists the names that are registered, so a mistyped one can be fixed.
  Names are not secret: they appear in every command and Permission rule.
  A failure prints nothing else from the file. A missing or unreadable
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
- **What `orient` adds for an identity:** its name, its login, the access
  GitHub gives it on the repo (`viewerPermission`), and whether it may
  write the linked board, so that an identity too weak for a write is
  known before the write.

Rejected: a token in the file, as fjw has (a second secret at rest, and
rotation in two places); a GitHub App per identity (an installation and a
key to manage for what is one person's machine); a default identity, or
one from the environment (ADR 0018 rejects both).

## The Actor ID marker

[ADR 0035](../../adr/0035-a-forge-write-carries-the-actor-id-only-in-a-comment-or-a-description.md)
(a forge write carries the Actor ID only when it leaves a comment or a
description) decides which writes are marked. A write that leaves a
comment or a description carries the Actor ID. Every other write is left
unmarked: a label, a link, a board field, a kind, a priority, a parent,
a title, a deletion, clearing the waiting mark, and a change to the
tracker's own labels or board. This section says how the mark is made.

- **Form.** The marker is the last line of the comment or description: an
  HTML comment that ghw reads, holding `name=value` pairs. Above it, one
  visible line says in words that an agent session wrote this and gives
  its Actor ID, because under a person's own account the marker is the
  only thing that tells the person's own writing from an agent's, and a
  hidden one tells nobody who is reading the Issue. ghw reads only the
  hidden part, and only as the last line, so a quoted copy is never taken
  for a marker.
- **What it holds:** the Actor ID; the Verb that wrote it; that Verb's
  closed-set values where it has any (the state a claim, release, move,
  reopen, or request names; the Close Reason; the other Issue of a
  duplicate or supersede); a key for re-runs
  ([below](#what-each-verb-does-on-github)); and, after an edit, the
  Actor ID of the last editor beside the author's.
- **What reads it.** The ownership check reads who filed an Issue and who
  holds its claim. `issue comment edit` and `delete` read who wrote a
  comment and refuse one written for another Verb. A re-run reads the key.
- **`issue edit body` keeps the filer.** ghw reads the description, takes
  the marker off, and writes the new text with the same filer and the
  editor added. A description with no marker was filed outside ghw, and an
  edit adds one that names the editor only.
- **One form for both forges.** fjw is meant to write the same marker,
  which its own scoping decides (`agent-tooling-u9n.25`). The code that
  writes and reads it is shared code, and its exact syntax is fixed where
  that code is built (`agent-tooling-u9n.33`, ghw and fjw write and read
  one Actor ID marker through shared code).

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
| Close Reason | a `close-reason:` Stand-in Label, and GitHub's nearest close reason | the same |
| Issue Priority | the board's `Priority` option | a `priority:` Stand-in Label |
| Issue Kind | a `kind:` Stand-in Label | the same |
| Waiting on a person | the `human` Stand-in Label | the same |

GitHub's nearest close reason: `done` is `completed`; `rejected` and
`superseded` are `not_planned`; `duplicate` is `duplicate`, set only by
`issue duplicate` and `issue merge`, with the other Issue.

**Where a board is linked, the board is the record.** A `state:` or
`priority:` label left on an Issue from before the board is read only
when the board holds no value for that Issue. Carrying an Issue onto the
board leaves its label in place, since `tracker apply` removes nothing;
a label that agrees with the board is only waiting for `tracker prune`,
and one that disagrees, or stands where the board has no value, is
reported as a problem ([Issues changed outside ghw](#issues-changed-outside-ghw)).
A Verb that sets a state or a priority on such a repo writes the board
and removes the leftover label, so the two never disagree after a write
by ghw.

**A state label is swapped by adding the new one and then removing the
old,** two requests, so an Issue is never without a state. ghw never
replaces an Issue's whole label set, which would undo a label someone
else added in between. A run that stops between the two leaves two state
labels, which the reads report and the re-run repairs.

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
outside ghw, which the reads report like any other outside change. If
GitHub later lets a repo define its own types or statuses, the question
is reopened, with an ADR.

Rejected: setting the owner's type of the same name beside the kind
label, as the close reason is mirrored (a second write that is silently
dropped without push access, for a filter in GitHub's interface that
covers half the kinds).

### Stand-in Label names

A Stand-in Label is named `<what>:<token>`, where the token is the
Tracker Schema name's token by the grammar's rule: `kind:bug`,
`priority:p1`, `state:needs-triage`, `close-reason:duplicate`. The
waiting mark is `human`, which the grammar fixes. bdw's scoping
(`agent-tooling-84n3.1`) proposed `state:<token>` and
`close-reason:<token>` for Beads and asked whether the forges want the
same derivation. ghw does, and adds the two prefixes Beads has fields
for, so one function in shared code can name a Stand-in Label for every
Wrapper.

- The prefix keeps a Stand-in Label apart from every declared label and
  from GitHub's stock labels: a bare `duplicate` already exists on most
  repos and is put on open Issues by people.
- ghw can tell its own labels by name alone, so `issue label add` and
  `remove` refuse them without reading the schema.
- A label axis the schema declares under one of the four prefixes is a
  problem in the Tracker Schema, which `orient` and `tracker plan` report.

Repos set up with today's ghw carry bare Kind Labels (`bug`), bare
priority labels (`P1`), and sometimes a label named for a state.
`tracker apply` renames each to its new name where the new one does not
exist yet. GitHub's documentation says a renamed label stays on every
Issue that carries it, so no Issue loses its kind or priority and the
change is one request per label; the smoke check confirms it.

Rejected: bare names for kind and priority only (two naming rules, and
`bug` still reads as a label anyone may add); the schema's name with its
spaces and capitals (`state:Needs Triage`), since a label has then a
second spelling beside the token; `closed:` for the Close Reason (a
second prefix for what bdw already calls `close-reason:`).

### The board

"The board" is the one open Projects v2 board linked to the repo. GitHub
is adding a second thing it calls a board (a layout of saved issue views,
grouped by issue status); ghw's help says "project board" at first
mention and never means that one.

- **Which board.** With exactly one open linked board, that is the board.
  With none, the repo records state and priority in Stand-in Labels. With
  several, `orient` reports them and every Verb that needs the board
  refuses (exit `2`: the state the call acts on must change) until the
  owner unlinks or closes the others. No local file chooses: the new
  Verbs do not read `TRIAGE.md`, and the `--project` override goes. Where
  a repo with several boards records its choice is
  `agent-tooling-2340.5` (give the triage digest's issue number and the
  board choice a home once `TRIAGE.md` is gone).
- **Fields the schema does not describe.** `Size` and `Last Triaged` stay
  on the board as ghw's own, as today, and no Verb in the grammar writes
  them ([What the rebuild drops](#what-the-rebuild-drops)). Any other
  field on the board is left alone and listed by `tracker plan` as not
  described.

### When the tracker lacks the place for a value

- **The Tracker Schema can be read, and the Stand-in Label or the board
  option for a value it declares is missing.** The Verb refuses (exit
  `2`) and names `tracker apply`, which creates it. A Verb never creates
  a label or an option on its own, since that is a change to the
  tracker's structure that an owner grants separately. The one exception
  is `human`, which `issue human-input request` creates when it is
  missing, as the grammar says.
- **The Tracker Schema cannot be read.** The ruling of 2026-11-25 stands
  ([How a Wrapper uses the schema](../use-issues/design.md#how-a-wrapper-uses-the-schema)).
  Applied to Verbs that take a schema value: a Verb that names a kind, a
  priority, a state, or a Close Reason goes ahead when the tracker
  already has the place for that token (the Stand-in Label exists, or the
  board has the option) and warns; otherwise it refuses, since nothing on
  the tracker can record the value.

So on a repo with neither a Tracker Schema nor Stand-in Labels, a third
party's for one, ghw can read, search, and add a comment, and the
`issue any` Verbs that name no schema value work (a title, a
description, a label in the live registry, a link, a parent, a comment
edit). Nothing can be filed, claimed, moved, or closed there, so the
caller can own no Issue and the default Verbs on an Issue refuse; it can
still edit or delete a comment it added. Filing there works today, with
a warning, and is lost
([What the rebuild drops](#what-the-rebuild-drops)).

## What each Verb does on GitHub

ghw keeps calling `gh` (`gh api` for REST and GraphQL), now with the
identity's token. Three rules hold for every Verb.

- **One pre-read.** The GraphQL read that fetches `TRACKER.md` also
  returns the identity's access to the repo, so a Verb that sets a label,
  an assignee, or a field refuses (exit `4`) before writing when the
  identity has read access only. After a write that sets labels or
  assignees, ghw compares what GitHub returned with what it sent and
  fails (exit `4`: GitHub did not let the identity make the write) if
  any was dropped. A board write depends on the identity's
  access to the project and on its token's `project` scope, which
  `orient` reports and the write's own error shows.
- **An Issue is a number in `<repo>`.** Every Verb that takes an Issue
  refuses a pull request's number (exit `2`: the wrong kind of object).
  That answers `agent-tooling-642` (whether ghw's issue Verbs act on pull
  request numbers) for the issue Verbs; its question about the
  pull-request Verbs stays open. An Issue in another repo cannot be
  named: the identity and the rule are granted for one repo. Help says
  so.
- **Several requests, one call.** A Verb that makes more than one write
  makes its marked write first: its comment, or for `issue create` the
  Issue itself, or for `issue merge` the survivor's description. Every
  later step sets a value and can be repeated without harm. A run that
  stops part way exits `5`, says which steps landed, and says to run the
  same call again.
  - **The key.** The marker's key is a digest of the Actor ID, the Verb,
    the Issue, the call's closed-set values, and the file's content
    where the Verb takes a file.
  - **What counts as the same call.** A call continues an earlier run
    only when the Issue's latest marked comment carries its key.
    Anything marked since, by anyone, makes the call new: a claim after
    a release posts again, though its key is the one the first claim
    had. A person's unmarked comment in between changes nothing.
  - **What a continued call does differently** is two things and no
    more. It does not post its comment again. And it takes the
    ownership check as passed by the comment it finds, which the caller
    wrote while it held the Issue: a release that stopped after its
    comment has already ended the caller's claim, and a fresh check
    would refuse the re-run. Every other check runs again, and every
    step is applied again. It exits `0` and says that it continued a
    run, which comment it found, and which steps it made.
  - **`issue comment add` is stricter,** since its comment is all it
    does and a wrong match would drop a comment someone meant to post.
    It is a repeat only when the Issue's latest comment of any kind, a
    person's included, carries its key. Then it posts nothing, says so,
    and gives the comment's ID. The same file posted twice in a row
    posts once; to say the same thing twice, the file must differ.
  - **A filing continues** only an Issue that is still open, among the
    30 that the identity filed most recently (the number is for the
    build to confirm, `agent-tooling-fyxo.11`). The same file filed
    again while the first Issue is open returns that Issue; after it is
    closed, it files a new one.
  - **What this cannot tell.** A change made outside ghw leaves no
    marker. So a run that stopped cannot be told from one that finished
    and that a person then undid by hand: a close repeated with the
    same reason file, after a person reopened the Issue in GitHub's own
    interface, closes it again without a second comment. Help says so.

  So a stopped call that is run again posts no second comment, unless
  something marked was written to the Issue in between; then the call is
  new, is checked as new, and posts again.

| Verb | Requests, in order | What it guarantees and refuses |
|---|---|---|
| `orient` | one GraphQL read: schema file, access, labels, linked boards with fields and options | reports the schema with each value's token, where each value is recorded, the board and its conformance, the link types (`blocked-by`, `relates-to`), the identity, and the caller's Actor ID |
| `issue show` | one GraphQL read per call for the Issues named, with labels, board item, parent, sub-issues, both link types, assignees, and comments | the Issue as the grammar lists it, plus its assignees and a list of problems (below) |
| `issue list` | one GraphQL read per 100 Issues, each with its latest comments | filters by label on GitHub's side and by everything else in ghw; see [Claims](#claims) for what a claim costs |
| `issue search` | one GraphQL `search`, every line in it, bounded to `<repo>` and to Issues | titles, descriptions, and comments; at most 20 lines a call and 50 hits; a line is words of letters and digits, with `_`, `.`, `-`, and `/` allowed inside a word, and anything else is refused: a colon, a quote, a parenthesis, a leading `-`, and a bare `AND`, `OR`, or `NOT`; shows the matching lines of the title and description, and says when the match was only in a comment |
| `issue create` | look for an earlier run; create with the kind label, declared labels, and (no board) state and priority labels; add each blocker; set the parent; (board) add the item, set `Status` and `Priority` | refuses a missing required label, an undeclared label, a closed state; the description carries the filer's marker; blockers come straight after the creation, so the time in which the Issue is listed as ready work it is not is as short as it can be |
| `issue comment add` | look for an earlier run; post | carries the marker |
| `issue comment edit`, `delete` | read the comment; edit or delete | refuses a comment whose `issue_url` is not `<issue>`'s, one written for another Verb, and (without `any`) one the caller did not write |
| `issue claim` | read the Issue and its markers; post the claim; read again; set the state; assign | refuses a closed Issue (exit `2`); posts no comment when the caller already holds the Issue; see [Claims](#claims) |
| `issue release` | post the note; set the state; unassign | only the caller's own claim; `any release` ends another's, and does nothing and succeeds when nobody holds the Issue |
| `issue move` | post the note; set the state | `Status` on the board, or the state label swapped |
| `issue edit title` | one update | unmarked |
| `issue edit body` | read; update with the marker kept | see the marker section |
| `issue edit kind`, `priority` | a label swap, or the board's `Priority` | unmarked |
| `issue label add`, `remove` | one request | refuses a Stand-in Label; `add` refuses an undeclared one |
| `issue link add`, `remove` | one request | `blocked-by` and `relates-to`; refuses a self-link; 50 links per type is GitHub's limit |
| `issue parent set`, `clear` | one request | sub-issues: one parent, 100 children, eight levels, same owner |
| `issue parent create` | as `issue create`; then one request per child | the key makes a re-run reuse the parent it filed |
| `issue close` | post the reason; set the `close-reason:` label and (no board) remove the state label; close with the nearest reason; (board) set `Status` to the closed state | refuses `duplicate` and `superseded` where the schema declares them; on an Issue closed outside ghw it records the Close Reason and the reason |
| `issue reopen` | post the reason; reopen; remove the `close-reason:` label; undo a duplicate mark; set the state | more authority than a close is the rule set's to give, not the Verb's |
| `issue duplicate` | `issue close`'s steps, closing as `DUPLICATE` with the canonical Issue | the link is GitHub's own |
| `issue supersede` | `issue close`'s steps, closing as `not_planned`, with a reason that names the successor | GitHub has no such link, so the comment is the link |
| `issue merge` | rewrite the survivor's description, which keeps its marker; `issue duplicate`'s steps for each other Issue, with a reason ghw writes | checks every Issue it touches; the rewrite is the same on a re-run |
| `issue human-input request` | post the note; add `human`; set the state | the note ends the caller's claim if it holds one, and never another's |
| `issue human-input clear` | one request | unmarked |
| `issue delete` | one GraphQL mutation | refuses (exit `4`) when GitHub says the identity may not delete, and says who can |
| `tracker plan`, `apply`, `prune`, and the board's creation | see [The tracker Verbs](#the-tracker-verbs) | |

Each `issue any` twin is built with its default Verb: the same code with
the ownership check off and the warning on.

No Verb posts more than one comment to an Issue it changes, so ghw adds
one notification per reason-carrying act. GitHub sends its own as well
when an Issue is closed or reopened. That a label, a board field, or an
edited comment notifies nobody is GitHub's documented silence, not a
tested fact.

### Claims

A claim is a comment that carries the claimer's Actor ID
(`docs/projects/use-issues/2026-11-13-proposal.md`, "Claims, ready, and
assignee on a forge").

- **Who holds an Issue.** An open Issue is held by the author of the
  earliest claim that follows its latest claim-ending comment: a release,
  a request for a person's input by the holder, a close, or a reopen.
  Earliest is by creation time, and by comment ID where two times are
  equal. A release does not delete the claim; it is a comment that ends
  it, so the log stays whole. The use-issues proposal says the latest
  claim or release decides; "earliest after the latest ending" is the
  same rule made exact for two claims that cross.
- **A claim is not atomic, so ghw checks twice.** It refuses (exit `2`)
  when another Actor already holds the Issue, posts the claim, then reads
  again. If another Actor's claim got in first, the caller's claim holds
  nothing, and ghw says so and exits `2`; its comment stays in the log
  and is ended by the holder's release like every claim before it. The
  second read narrows the race and cannot close it: two claims posted
  within GitHub's own read delay may each see only themselves. Two
  sessions that share an Actor ID cannot be told apart, here as on Beads.
- **A claim never expires,** and a close or a reopen made outside ghw
  leaves no marker, so a claim survives it. `issue show` and
  `issue list` give the holder and since when, so a stale one can be
  seen, and `issue any release` ends it. Help says all of this.
- **What listing costs.** `issue list` asks for each Issue's 30 latest
  comments in the same request that lists it. It looks further back only
  for an Issue that has more comments and no claim-ending marker among
  those 30, since an earlier claim may lie outside them. A list of 100
  Issues is one request. GitHub's published formula charges by the
  connections a query asks for and not by the comments returned, which
  puts it at a few points of the 5,000 an hour; that is a reading of the
  formula and has not been measured. `--claimed=` and `--ready=yes`
  therefore cost no request per Issue in the ordinary case.
- **Assignees are routing** and hold nothing, as the use-issues proposal
  decided. ghw reports them in `issue show` and `issue list`, and
  `issue claim` warns when the Issue is assigned to an account other than
  the identity's, because a person claims by assigning themselves and the
  agent should see that before it starts. A claim assigns the identity's
  account only when nobody is assigned. Its marker, written first,
  records that nobody was and that the claim will assign; the release
  that ends it unassigns only then. A release that stops before its last
  step, and is then overtaken by another Actor's claim, leaves its
  assignment behind: the reads report it as a problem, and the next
  claim on an Issue nobody holds counts it as nobody assigned, removes
  it, and assigns its own account. One limit follows, and help states
  it. ghw cannot tell an assignment a claim made from the same account
  assigned by hand at any time after that claim's read, a finished
  release included, since an assignment carries no mark. So a person who
  assigns that account by hand may see it reported as left by an ended
  claim, and lose it at the next release or claim. That matters only for
  an identity that is the person's own login. Ready work ignores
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
| open, with a `close-reason:` label | the state as recorded; "carries a Close Reason while open" |
| closed, no `close-reason:` label | Close Reason null; GitHub's own reason beside it |
| closed, with a state label, or a board `Status` that is an open state | "recorded as open while closed" |
| two kind or two priority labels, or none | the value null; the labels named |
| on the board with a `Status` or `Priority` the schema does not declare | the option's name; "not declared" |
| a board is linked, and the Issue carries a `state:` or `priority:` label that disagrees with the board, or the board has no value | the board's value, or the label's where the board has none; "recorded in a label on a repo with a board" |
| assigned to an account by a claim that has since ended | the assignee; "left by an ended claim" |
| a Stand-in Label for a value the schema no longer declares | the value null; the label named |

A Verb that sets a value repairs it: a state swap leaves exactly one
state label, a write to the board removes a leftover label, and
`issue close` on an Issue already closed records the Close Reason, as the
grammar says. A filter for Issues with problems is not in the grammar; a
triage pass reads the rows, and whether it needs a filter is
`agent-tooling-2340.1`'s to say (a ghw Verb that lists every Issue with
its triage fields).

## The tracker Verbs

`tracker plan`, `tracker apply`, and `tracker prune` take over from
`ghw-label-sync` and `ghw-board-sync`, and keep their rules: the schema
is read from the default branch, destructive changes need every section
they derive from complete, and a board's options are changed only in ways
that keep each item's value
([design.md](design.md#schema-sync-bootstrap-grade-declarative)). What
follows assumes the [changes to the grammar](#changes-to-the-grammar)
proposed below.

- **`tracker plan <where>`** reports every difference: labels to create,
  rename, recolour, and delete; Stand-in Labels likewise; on a board, its
  fields and options; Issues whose state or priority is recorded in the
  place the repo no longer uses; Stand-in Labels for values the schema
  dropped, with the Issues that carry them; and what `prune` would refuse
  on. With `--schema-ref=<branch>` it reads `TRACKER.md` from that
  branch, so an owner sees what a change to the schema would do before
  merging it. `apply` and `prune` read the default branch only.
- **`tracker apply <where>`** makes the changes that remove nothing. It
  creates and updates declared labels and Stand-in Labels (`human`
  included), renames today's bare labels, and, where a board is linked,
  adds its missing fields and options. Where a board is linked and an
  Issue, open or closed, holds a state or a priority only in a label, it
  puts the Issue on the board with that value. **It never creates a
  board.**
- **The board's creation** is a Verb of its own,
  `tracker board create <where>`. It creates the project board the schema
  asks for, links it, as `ghw-board-sync new` does today, and carries
  every Issue's state and priority onto it in the same call, closed
  Issues included, so that the repo is never left with a board that holds
  nothing. It is its own Verb because it changes where the repo records
  state and priority, which an owner chooses, and `tracker apply` must
  stay safe to run on a repo that wants no board. It refuses (exit `2`)
  when a board is linked. A run that stops part way exits `5` and names
  `tracker apply`, which finishes the carrying.
- **`tracker prune <where>`** makes the destructive changes `plan`
  listed: it deletes undeclared labels, deletes the `state:` and
  `priority:` labels a board has taken over from, deletes the Stand-in
  Labels of values the schema dropped, and removes undeclared board
  options.
  - **Nothing is lost first.** It deletes a `state:` or `priority:` label
    on a repo with a board only when every Issue that carries it has a
    value on the board. It deletes the Stand-in Label of a dropped value
    only when no Issue carries it: an open Issue is moved first, and a
    closed Issue keeps the label of a dropped Close Reason, which `plan`
    goes on reporting. It removes an option only when no item holds it.
  - **Where a removed option's Issues go** is not an argument. A closed
    Issue on a removed option moves to the schema's closed state, by
    today's rule. Every other item must be moved before the prune, with
    `issue any move` or `issue any edit priority`; `prune` refuses (exit
    `2`) while any is left, naming each Issue and the call that moves it.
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
work backwards without anyone judging the move); the board's creation
leaving the carrying to a later `tracker apply` (between the two calls
every read would find a board that holds nothing).

## Changes to the grammar

The grammar's text under `tracker` leaves three things to the Wrapper
that needs them: "which board, whether to create one, where the Issues of
a removed option go", to be "defined here when the Wrapper that needs it
is scoped", as "a required positional or a Verb of its own, and never a
flag". These are ghw's answers, and the other changes its scoping found.
None is ratified. The grammar lists them under
[Proposed changes, not yet ratified](../verb-grammar/proposal.md#proposed-changes-not-yet-ratified),
and `agent-tooling-u9n.36` (the grammar and the shared Verb table take
the changes ghw's scoping proposed) folds in the ones the maintainer
ratifies. The Issues below that build on one of them wait on it.

| # | What it changes | Today | Proposed | Why, in one case |
|---|---|---|---|---|
| 1 | Whether to create a board | `tracker apply` adds a missing "board, fields, and options" | a Verb of its own, `tracker board create <where>`, graded a change; bdw and fjw omit it; it joins "Names that needed judgement" | an owner who runs `tracker apply` to fix a label's colour on a repo with no board would otherwise get a board, and the repo's state and priority would move to it |
| 2 | What `tracker apply` does to a board | adds it where missing | never creates one; on a linked board, adds fields and options and carries over what Issues still hold only in labels | a board linked by hand, or a creation that stopped half way, leaves Issues whose state is only in a label |
| 3 | Which schema `tracker plan` reads | the default branch's | a flag, `--schema-ref=<branch>`, on `plan` alone; a flag passes the grammar's rule here because it says where a read reads, adds no step, and leaves a rule nothing to pin | an owner editing `TRACKER.md` on a branch wants to see the labels and Issues it would touch before merging |
| 4 | Where a removed option's Issues go | `tracker prune` removes undeclared options "after moving their Issues" | a closed Issue moves to the closed state; `prune` refuses (exit `2`) while any other item holds the option: an open Issue, a draft, or a pull request | a schema that drops `Needs Eng Design` has five open Issues there; no rule can say which state each belongs in, so someone judges each move |
| 5 | What `tracker prune` deletes | undeclared labels and options | also the `state:` and `priority:` labels a board has taken over from, and the Stand-in Labels of dropped values, each only once no Issue would lose a value | after a board is created, 12 `state:` labels are left that nothing reads |
| 6 | Which board | left to the Wrapper's scoping | the one linked board; several linked is refused (exit `2`), and no argument chooses | a repo linked to a team board and a roadmap board: a flag or a file choosing one is a second source for where state lives |
| 7 | What a read returns | the fields the grammar lists | also the assignees, and a list of problems | an Issue closed by a merged pull request has no Close Reason; the row says so, where a null alone would read as a ghw fault |
| 8 | How a Stand-in Label is named | the grammar fixes `human` only | `<what>:<token>` for every Wrapper, from one shared function | bdw and ghw would otherwise each derive `close-reason:duplicate` in their own code, and drift |
| 9 | ghw's cells in "What differs by platform" | claim: listing costs a read per Issue; release: "removes the claim"; `relates-to` "once confirmed"; search's "rate limit sets the cap on lines"; `tracker`: "labels and the linked board" | claim: read again after posting, earliest stands, never expires, no read per Issue; release: a comment ends the claim; `relates-to` confirmed; search through GraphQL, covering comments; `tracker`: labels and the one linked board, with the Verb that creates it | the live check of 2027-01-01 ([above](#what-was-checked-live)) |

fjw's cells for `issue claim` and `issue release` read "as ghw", so
change 9 touches them; what they become is fjw's scoping's to say
(`agent-tooling-u9n.25`). Whether bdw honours `--schema-ref=` or refuses
it is bdw's scoping's (`agent-tooling-84n3.1`).

Which writes carry the marker is no change to the grammar from this
document: ADR 0035 decided it, and the grammar's paragraph on the marker
and the lexicon already follow that ADR.

## What ghw needs from shared code

The first row is shipped
([the grammar's design](../verb-grammar/design.md)). The rest lands on
`main` before the ghw Issue that uses it. The second row is built by the
first Wrapper to reach it, which may be ghw; this scoping's answer to its
open question is one shared module, since three Wrappers must print the
same errors to the character.

| Shared code | Issue | First ghw Issue that needs it |
|---|---|---|
| The Verb table, its test, the token function, the argument parser | `agent-tooling-u9n.29`, shipped | `agent-tooling-fyxo.2` |
| Dispatch to a Verb, usage errors, and help pages from the table | `agent-tooling-u9n.32` | `agent-tooling-fyxo.2` |
| One reader for the TOML subset with tables | `agent-tooling-u9n.35` | `agent-tooling-fyxo.3` |
| Writing and reading the Actor ID marker, and the key | `agent-tooling-u9n.33` | `agent-tooling-fyxo.8` |
| Who holds a claim on a forge, and whether an Actor ID is the fallback that sessions share | `agent-tooling-u9n.34` | `agent-tooling-fyxo.8` |
| The ratified changes to the grammar in the table, with the Stand-in Label's name | `agent-tooling-u9n.36` | `agent-tooling-fyxo.4` |

Rows two to five were filed by the session that built the first, from
this scoping's note on it. The last was filed after this scoping's
review.

## Rollout

- **Built beside the old.** `ghw` (one command) is built beside the
  `ghw-*` executables on `integrate/grammar-ghw`. The new Verbs exit by
  the six-code [Exit-code contract](../../index.md#exit-code-contract)
  from the start, which is what `agent-tooling-cjvo.2` (migrate the ghw
  Verbs to the six-code contract) asks of the issue, label, and board
  Verbs.
- **A canonical rule set** ships as `skills/use-github/rules.json`, in
  the shape of `skills/use-bd/rules.json`, with the repo and the identity
  as placeholders a consumer fills in, and a test that every Verb help
  lists is placed by it. Its tiers, to be reviewed where it is built:
  - allowed: help, `orient`, the reads, `issue create`,
    `issue comment add`, the claim, release, and move, the edits and
    labels of the caller's own Issues, a `relates-to` link,
    `issue parent set` and `clear`, `issue close` with `done`,
    `issue duplicate`, `issue supersede`, the waiting mark, and
    `tracker plan`;
  - asked: every `issue any` Verb, `issue reopen`, `issue delete`,
    `issue merge`, the comment edit and delete, a `blocked-by` link
    (a wrong one hides work), `issue parent create`, `issue close` with
    any other reason, `tracker apply`, `tracker prune`, and the board's
    creation.
- **One repo cannot be written by both.** Once `tracker apply` has
  renamed a repo's labels, `ghw-label-sync` would recreate the bare ones
  and offer to delete the new, and `ghw-issue-create` would look for a
  bare Kind Label that is gone. So a repo moves in one sitting: its owner
  registers its identities, a session regenerates its rules from the rule
  set, and the owner approves `tracker apply`. Before that only the old
  Verbs are used on the repo, and after it only the new. What holds a
  session to that is the repo's rules: the regenerated set grants the
  new Verbs and no longer the old executables. `ghw-label-sync`, the one
  old executable whose write would undo the move, also refuses on a
  moved repo and names `ghw help`; how it tells one, without taking a
  repo that already uses `kind:` or `priority:` labels of its own for
  moved, is for the build to settle (`agent-tooling-fyxo.23`). On the
  machine the two sets stay installed side by side until every consumer
  has moved.
- **The platform's change to `main`** carries the Verbs, the rule set,
  the skills' spellings (`create-issue`, `work-issue`, `triage-issues`,
  and `skills/setup-issue-tracker/github.md` name the new Verbs), and the
  ghw project's docs rewritten as living docs.
  - **The epic asks for a different order:** "every consumer's rules
    regenerated before use-github's issue text shrinks to a pointer". A
    session in a repo that has not moved would otherwise be taught Verbs
    its rules do not grant. The tech lead session's brief for this run
    has the platform's change carry the skills.
  - **Recommended:** the skills change with the Verbs, and `use-github`
    keeps one short section that says a repo not yet moved uses the old
    executables and lists their spellings. That section goes when the old
    executables do. The epic's criterion is then met in substance, and
    the maintainer rules on the wording.
- **Before that change, a live smoke check** on a throwaway repo that the
  maintainer creates.
- **After it, per consumer,** the move above. Which repos those are is
  the maintainer's to list.
- **Last, the old executables are deleted,** once no consumer's rules
  name them. `ghw-pr-*` stay as they are.
- **The triage scripts are untouched.** They have their own library, keep
  reading `TRIAGE.md`, and attach bare Kind Labels by name. A repo that
  runs them moves only after `agent-tooling-2340` (the triage scripts
  become Verbs) replaces them.
- **This repo's own project board** still carries `Done` and `Rejected`
  (`agent-tooling-u9n.26`, migrate the live boards). `tracker apply` and
  `prune` are how that migration runs once they exist.

### What the rebuild drops

Three things today's executables do have no Verb in the grammar. Each is
the maintainer's to accept or to send back as a change to the grammar.

- **Filing into a repo with no Tracker Schema.** `ghw-issue-create` files
  there today, with a warning. `issue create` names a kind, a priority,
  and a state, and nothing on such a repo can record them. Recommended:
  accept it. ghw is for repos set up for it, and an Issue on a third
  party's repo (an upstream bug, say) is filed by a person, or with raw
  `gh` at a prompt.
- **Writing a board's `Size`.** `ghw-board-set` sets any single-select
  field. The grammar has Verbs for state and priority only. The triage
  scripts keep their own write until `agent-tooling-2340`. Recommended:
  accept it until a consumer needs `Size` from a Verb.
- **Choosing among several linked boards,** by `--project` or by
  `TRIAGE.md`. Recommended: accept it ([The board](#the-board)).

## The Issues this becomes

Filed under `agent-tooling-fyxo`, in the order they are to be done. Each
is one session's work and lands as one change into
`integrate/grammar-ghw`, except the last, which lands on `main` after the
platform's change and waits on the maintainer.

Only the first builds on the ratified grammar alone. The rest build what
this document proposes, so `agent-tooling-fyxo.3` and
`agent-tooling-fyxo.4` are blocked by `agent-tooling-fyxo.1` (this
scoping), which stays open until the maintainer has ruled. Every later
Issue waits on one of those two, except the rule set
(`agent-tooling-fyxo.19`), whose tiers the maintainer reviews in its own
change.

| Order | Issue | Outcome |
|---|---|---|
| 1 | `agent-tooling-fyxo.2` | `ghw` runs as one command with `help`, and refuses what the grammar refuses |
| 2 | `agent-tooling-fyxo.3` | Every `ghw` call acts as a named Forge identity from Machine Config |
| 3 | `agent-tooling-fyxo.4` | `ghw orient` reports the schema's tokens, where each value is recorded, the board, the identity, and the Actor ID |
| 4 | `agent-tooling-fyxo.5` | `ghw tracker plan` and `apply` bring a repo's labels and Stand-in Labels to its Tracker Schema |
| 5 | `agent-tooling-fyxo.6` | `ghw tracker apply` and the board's creation bring the project board to the schema and carry state and priority onto it |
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
| 19 | `agent-tooling-fyxo.20` | The skills name the new Verbs |
| 20 | `agent-tooling-fyxo.23` | The ghw docs describe the new Verbs, and the old executables point to them |
| 21 | `agent-tooling-fyxo.21` | The new Verbs pass a live smoke check on a throwaway repo |
| 22 | `agent-tooling-fyxo.22` | The old issue, label, board, and orient executables are deleted |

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
- that a label or an assignee written under an identity with read access
  is dropped silently, and what a board-field write without the `project`
  scope returns;
- how soon a read after a write is current, which bounds what the second
  read of a claim can catch;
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
- **Marking a comment as finished by editing it at the end of a run.**
  It would tell a stopped run from a finished one exactly, and so remove
  the limit stated under
  [What each Verb does on GitHub](#what-each-verb-does-on-github). It
  costs one more write for every Verb that comments, and GitHub would
  show every comment ghw posts as edited.
- **Making the changes to the grammar in its body now.** None is
  ratified, and the shared Verb table's test holds the table to the
  grammar's text, so the text and the table change together, in one
  change on `main`.
