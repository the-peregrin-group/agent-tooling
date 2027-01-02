---
status: wip
---

# fjw's issue and tracker Verbs on the shared grammar: proposal

This document captures state as of 2027-01-02. For current state, see
[index.md](index.md) and [design.md](design.md).

Nothing here is built, and nothing here is ratified. While its status is
`wip` this proposal is revised in place, and its history is in git. It
stays `wip` until the live smoke check at the end of the work has run,
since the probe and the building will correct it. It is
the scoping of `agent-tooling-1vr` (implement the fjw issue and label
Verbs), written under `agent-tooling-u9n.25` (scope those Verbs and break
them down). Capitalized terms are defined in
[`LEXICON.md`](../../../LEXICON.md).

The contract it builds to is the
[Verb grammar proposal](../verb-grammar/proposal.md): the Verb names, the
usage lines, the rules on arguments and flags, the help form, and how a
Wrapper may differ are fixed there and not repeated here. This document
says only what the grammar leaves to Forgejo: who fjw acts as and what
that account must be granted, where each value is recorded, what each
Verb does and guarantees on Forgejo, which Verbs fjw omits, what the
[2026-12-31 paper checks](../verb-grammar/2026-12-31-paper-checks.md)
handed over, what becomes of the rulings of 2026-10-24, and how the work
is cut. It also proposes changes to the
grammar. None of those is made in the grammar's ratified text: they are
listed there under
[Proposed changes, not yet ratified](../verb-grammar/proposal.md#proposed-changes-not-yet-ratified)
and argued here under [Changes to the grammar](#changes-to-the-grammar).

[issue-verbs.md](issue-verbs.md), the proposal of 2026-09-14, is
superseded by this one and is not the plan. Its labels followed no
schema; these follow the repo's Tracker Schema.

ghw's scoping (`agent-tooling-fyxo.1`, scope moving ghw's issue Verbs
onto the grammar) wrote the GitHub counterpart,
`docs/projects/ghw/issue-verbs-proposal.md`, which is on the branch
`docs/ghw-grammar-scope` until its pull request merges. Where the two
forges can behave alike, this proposal takes ghw's answer and says so,
since a second answer to the same question is what the grammar exists to
prevent.

## What is the maintainer's to decide

Each is written up where the link points, with a recommendation that the
rest of this document and the Issues filed from it assume.

1. **A Forge identity is a table in fjw's Machine Config that holds the
   account's login and its token** ([Forge identity](#forge-identity)).
2. **The issue Verbs need write access to the repo's issues,** which on a
   personal repo also lets the account push code. That is the cost of
   using them on Forgejo, and which grant a repo gives stays its owner's
   policy ([What the identity is granted](#what-the-identity-is-granted)).
3. **Stand-in Labels are named `<what>/<token>`** (`state/needs-triage`),
   so that Forgejo itself holds an Issue to one, and the same name is
   recommended for bdw and ghw in place of `<what>:<token>`
   ([Stand-in Label names](#stand-in-label-names)).
4. **fjw builds the parent Verbs the grammar omits today.** A child is
   recorded as a blocker of its Branch Issue, and names its parent in
   its own marker
   ([Branch Issues on Forgejo](#branch-issues-on-forgejo)).
5. **`blocked-by` is the only link type,** a new link's other end is an
   Issue and never a pull request, and no non-blocking link is emulated
   ([Links](#links)).
6. **`tracker prune` deletes an undeclared label from pull requests too,**
   and a label that pull requests need is declared in the Tracker Schema
   ([The tracker Verbs](#the-tracker-verbs)).
7. **The changes to the grammar,** each ratified like the grammar itself
   ([Changes to the grammar](#changes-to-the-grammar)).
8. **`agent-tooling-f4d` (set and clear Forgejo's exclusive label flag)
   is closed as superseded:** fjw sets the flag on its own Stand-in
   Labels, and no Verb in the grammar creates or edits a single label
   ([Exclusive scopes](#exclusive-scopes)).
9. **What becomes of the six rulings of 2026-10-24,** four of which
   change under the Tracker Schema and the grammar
   ([The rulings of 2026-10-24](#the-rulings-of-2026-10-24)).

One more is ghw's to put, and fjw follows the ruling: that the Actor ID
marker has a line people can see
([The Actor ID marker](#the-actor-id-marker)).

## What is known about Forgejo, and how

No Forgejo server was contacted for this scoping: fjw has no Verb that
reads a version or an issue, and its Machine Config is out of an agent's
reach. What follows rests on two earlier sources, and each claim below
names the one it comes from.

- **The live probes of 2026-10-24** (`agent-tooling-1vr.1`, run the fjw
  probes against a live Forgejo): Forgejo `15.0.2+gitea-1.22.0`, a
  scratch repo, acting as the machine account under a Write grant and
  then a Read grant. Written as "probed".
- **The paper check of 2026-12-31:** Forgejo's published API description
  and source at the head of development, a version 17 development build.
  Written as "read".

What neither shows is under
[What a live server must settle](#what-a-live-server-must-settle), and it
starts with the server version in use today, which nothing in this repo
records. An attended probe settles nearly all of it before the first Verb
that talks to Forgejo is built (`agent-tooling-1vr.27`, a live probe
settles what the fjw proposal could not). Below, "the probe" is that
Issue.

## Forge identity

Every fjw Verb in the grammar takes `<repo> <identity>`
([ADR 0018](../../adr/0018-every-forge-operation-names-its-forge-identity.md),
every forge operation names its Forge identity). The pull-request Verbs
(`fjw-pr-*`) are outside this work and keep acting as the one unnamed
account, until their own epic (`agent-tooling-u21p`).

- **The identity list** is fjw's Machine Config, the `config.toml` it
  already reads, with one table per identity, named by the identity:

  ```toml
  api_url = "https://forge.example.org"
  token = "..."            # the pull-request Verbs' account, as today

  [agent]
  login = "some-machine-account"
  token = "..."

  [me]
  login = "the-persons-own-login"
  token = "..."
  ```

  A name is lowercase letters, digits, and hyphens, so it has one
  spelling in a command and a Permission rule can pin it. It is none of
  the file's own keys (`token`, say), which TOML could not tell from a
  table of that name. `login` and
  `token` are both required in a table. The host stays the file's one
  `api_url`: an identity on a second host is not built. The top-level
  `token` is read only by the pull-request Verbs, and a Verb of the
  grammar never falls back to it. The file holds no policy: which
  identities an agent may use in which repo is a Permission rule.
- **The reader changes before the file does.** Today's reader takes a
  flat file and fails on a table, so a table added under the installed
  pull-request Verbs would make every one of them exit `1`. The change
  that reads identities also moves the pull-request Verbs onto the new
  reader, and the owner adds the first table only after installing it.
  Setup says so.
- **Where the file lives is unchanged by this work.** It is
  `~/.config/fjw/config.toml` today and moves to fjw's subdirectory of
  the Machine Config Directory under `agent-tooling-fpkl.6` (fjw's config
  moves to the Machine Config Directory); the tables move with it.
- **The credential stays in the file.** Forgejo has no credential store
  of its own on the machine, unlike `gh`. The token is never printed,
  logged, or passed in an argument, as today.
- **Why a login.** A claim assigns the identity's account when nobody is
  assigned (below), and Forgejo takes an assignee by login. The token
  cannot tell fjw its own login: that read needs the `read:user` scope,
  which the token lacks on purpose
  ([design.md](design.md#forgejo-api-mechanics)). So fjw cannot check
  before a write that the login is the token's. It checks after: Forgejo
  answers a comment or a filing with the account that made it. Where
  that is not the table's login, fjw warns that the table is wrong and
  goes on, since only assigning needs the login: a claim then assigns
  nobody, and says so.
- **Registering an identity is the person's act:** create the token in
  Forgejo, and write the table. No Verb does either, and an agent can
  neither read nor write the file. The deny rules that cover the
  directory today cover the tables.
- **What a failure says.** A name that is not in the file exits `3` and
  lists the names that are registered, so a mistyped one can be fixed.
  Names are not secret: they appear in every command and Permission rule.
  Nothing else from the file is ever printed. A missing or malformed
  file, and a table that lacks a key, exit `1`: the machine needs setting
  up, and the message names `skills/setup-issue-tracker/forgejo.md` and
  says registration is the person's.
- **`orient` before an identity exists.** Setup's first step on Forgejo
  becomes the owner's: register an identity and give its account access
  to the repo. Then `fjw orient <repo> <identity>` runs. An agent never
  reads the file to find a name: the repo's `CLAUDE.md` and its
  Permission rules name the identities it may use, and `fjw help` says
  so, since help takes no `<where>`.
- **What `orient` adds for an identity:** its name, its login, and the
  access Forgejo reports for it on the repo, so that an identity too weak
  for a write is known before the write.

This is ghw's design with two differences. The tables sit in the config
file fjw already has, where ghw's list is a file of its own. And each
table holds a token, where ghw keeps only a login because `gh` holds the
credential.

Rejected: a separate file for the list (the tokens would sit in two
files, both to deny and to rotate); giving the token `read:user` and
asking Forgejo for the login (one more scope and one more request on
every claim, for a fact the owner knows when writing the table); a
default identity, or one from the environment (ADR 0018 rejects both).

## What the identity is granted

The maintainer ruled on 2026-10-24 that a repo's grant is its owner's
policy, stated as information and never as a recommendation. So this
section says what each grant allows and recommends none.

| Grant on the repo | What fjw can do under it |
|---|---|
| Read | `orient`, every read, `tracker plan`, `issue comment add`, and `issue edit title` and `body` on Issues the account filed (all probed); `issue comment edit` and `delete` on the account's own comments (read, not probed) |
| Write on the repo's issues | everything else except `issue delete`: every Verb that sets a kind, a priority, a state, a Close Reason, the waiting mark, a label, or a link, and `tracker apply` and `tracker prune` |
| Admin | `issue delete`, and turning the repo's dependencies on |

- **Nearly every write needs Write,** because nearly every write sets a
  Stand-in Label, and Forgejo refuses a label write under Read (probed:
  HTTP 403 on every label route). Under Read nothing can be filed,
  claimed, moved, or closed through fjw.
- **What Write brings with it.** Under the Write grant the account could
  push (probed). That a collaborator's access is one level for the whole
  repo is inferred from that, and from the API's call that adds a
  collaborator, which takes one permission (read); the probe confirms
  it. So on a personal repo the Write grant also lets the account push
  code and merge. Merge safety
  then rests on branch protection with a merge whitelist that leaves the
  account out, which [design.md](design.md#forgejo-api-mechanics) already
  names as the fallback for the pull-request Verbs. In an organization a
  team can be given Write on issues and Read on code, which keeps the two
  apart.
- **The token's scopes** are `write:issue` and `read:repository`, the
  second for the repo's settings and its `TRACKER.md`. An identity whose
  token also serves the pull-request Verbs keeps `write:repository`.
  Whether the label routes sit under the issue scope, and whether reading
  an organization's labels needs one more, is for the probe.
- **A dropped label is never a success.** Under Read, Forgejo accepts a
  new Issue and silently drops its labels (probed: HTTP 201, no labels).
  After every write that sets a label, fjw compares what Forgejo returned
  with what it sent, and a label that was dropped is a failure that names
  the label and, for a filing, the Issue that now exists without it.
- **Which exit code a weak grant gets.** A call that changed nothing
  exits `4`: the refusal before the write, and a single write that
  Forgejo refused. A call whose first write landed and whose later one
  was refused or dropped exits `5`, as any call that stops part way
  does. Its message says the grant is what has to change, and that the
  same call finishes the work once it has. ghw's proposal gives `4` for
  a label GitHub dropped after the Issue landed, so the two forges
  differ as written. bdw's scoping proposes for the grammar that a Verb
  that stops after some of its writes exits `5`
  (`agent-tooling-u9n.37`, the grammar takes the changes bdw's scoping
  proposed). fjw's rule is that one, and the three Wrappers want one
  ruling.
- **A weak grant is refused before the write, where fjw can tell.** A
  Verb that sets a label reads the repo first and refuses (exit `4`) when
  Forgejo reports no write access. What Forgejo reports there is probably
  the account's access to the code, not to the issues (read). If so, the
  report is wrong in both directions for an account whose access to the
  two differs, a team in an organization for one, and fjw cannot refuse
  on it. The probe settles what the report means. If it cannot be
  trusted, the candidate to put in its place is a write that changes
  nothing: an update of one Stand-in Label that names no field, so it
  cannot undo a change `tracker apply` is making at the same moment.
  Forgejo refuses it under the rule that covers the other label writes
  (read). That rule may also admit an account that can write pull
  requests and not issues, for which the check would pass and the write
  fail. The probe tries both.
- **The worst case, if nothing can be checked before the write.** The
  comparison after the write still holds, and what a weak grant leaves
  behind differs by Verb:
  - a filing leaves an Issue with no kind, priority, or state, which fjw
    cannot delete, since deleting takes Admin. The failure names it, and
    a person labels or deletes it;
  - a Verb that posts its comment first (a claim, a release, a move, a
    close, a reopen, a request for a person's input) leaves the comment
    and no change of state. A claim made that way still holds the Issue,
    because the comment is the claim; the failure says so, and
    `issue release` ends it under the same grant. A close is the one
    that goes further: under Read the account can close an Issue it
    filed (probed), so that Issue ends closed with no Close Reason,
    which the reads report;
  - a Verb that only sets a label or a link is refused by Forgejo
    itself, and changes nothing.

## The Actor ID marker

A forge write carries the Actor ID only when it leaves a comment or a
description
([ADR 0035](../../adr/0035-a-forge-write-carries-the-actor-id-only-in-a-comment-or-a-description.md),
ruled under `agent-tooling-u9n.28`, how a forge write with no text
carries the Actor ID). A write with nowhere to put text is left
unmarked: a title, a label, a link, a kind, a priority, a deletion.

fjw writes and reads the marker ghw does, through the same shared code
(`agent-tooling-u9n.33`, ghw and fjw write and read one Actor ID marker):

- **Form.** The last line of the comment or description is an HTML
  comment of `name=value` pairs, which fjw reads. Above it, one visible
  line says that an agent session wrote this and gives its Actor ID.
  Forgejo's API returns a body as it was written, so the hidden line
  comes back (read; the probe confirms it).
- **What it holds:** the Actor ID, the Verb that wrote it, that Verb's
  closed-set values, a key for re-runs, and after an edit the last
  editor's Actor ID beside the author's. On fjw the marker of a child's
  description also holds its parent's number
  ([Branch Issues on Forgejo](#branch-issues-on-forgejo)).
- **What reads it:** the check on whose Issue it is (who filed, who holds
  the claim), `issue comment edit` and `delete` (who wrote the comment,
  and whether it was written for another Verb), and a re-run (the key).
- **`issue edit body` keeps the filer and the parent:** it takes the
  marker off the old description and writes the new text with the same
  filer, the same parent, and the editor added. A description with no marker was filed outside fjw, and an edit
  adds one that names the editor only.

The visible line is ghw's proposal to the maintainer, and fjw takes
whatever is ruled there. fjw asks one
thing more of the shared code than ghw does: the pair that names a
child's parent.

## Where each value is recorded

[ADR 0033](../../adr/0033-a-wrapper-set-label-records-what-a-tracker-has-no-field-for.md)
(a Wrapper-set label records what a tracker has no field for) and the
[use-issues design](../use-issues/design.md#where-an-issue-state-is-recorded)
fix the rule. Forgejo has no board and no field for any of these, so
every one is a Stand-in Label:

| Value | Where it is recorded on Forgejo |
|---|---|
| Open Issue State | a `state/` Stand-in Label |
| Closed | Forgejo's own closed; no state label |
| Close Reason | a `close-reason/` Stand-in Label |
| Issue Kind | a `kind/` Stand-in Label |
| Issue Priority | a `priority/` Stand-in Label |
| Waiting on a person | the `human` Stand-in Label |

### Stand-in Label names

A Stand-in Label is named `<what>/<token>`, where the token is the
Tracker Schema name's token by the grammar's rule: `kind/bug`,
`priority/p1`, `state/needs-triage`, `close-reason/duplicate`. The
waiting mark is `human`, which the grammar fixes.

The separator is a slash because of how Forgejo scopes a label: the scope
is everything before the last `/`, and only labels of one scope can be
made exclusive of each other. `state:needs-triage` has no scope, so
Forgejo would let an Issue carry two.

bdw's scoping proposed `state:<token>` and `close-reason:<token>`, ghw's
took that form and added `kind:` and `priority:`, and bdw's note on the
shared code says it can take the slash form if the forges want one
derivation. **Recommended: `<what>/<token>` on all three Wrappers,** from
the one shared function ghw proposed. It is the one form that works on
every platform, which is the grammar's own test for a difference, and
neither of the other two is built or ratified. GitHub takes a slash in a
label name. Whether Beads does has not been tried, and bdw's scoping is
the one to say. If the maintainer keeps the colon for Beads and GitHub,
the shared function takes the separator, fjw passes a slash, and nothing
else in this proposal changes.

- fjw tells its own labels by name alone, so `issue label add` and
  `remove` refuse them without reading the schema.
- A declared label that begins with one of the four prefixes is a
  problem in the Tracker Schema, which `orient` and `tracker plan`
  report. `human` is the waiting mark whether or not the schema declares
  it: both Tracker Schemas still do, until `agent-tooling-u9n.30` (the
  Wrappers own the label that marks an Issue as waiting on a person), and
  fjw reports nothing for it.
- Each Stand-in Label's description says which value it records and that
  fjw sets it.
- **Colours.** A state, kind, or priority label takes the colour the
  Tracker Schema gives that value. The schema gives a Close Reason no
  colour, and `human` is not declared, so those labels are created in the
  neutral colour ghw's label sync already uses (`ededed`), and a colour a
  person gives one afterwards is left alone. No change to the Tracker
  Schema is proposed for it.
- **Labels an owner made by hand.** Setup on Forgejo has told owners to
  create kind and priority labels by hand, each named for its value.
  `tracker apply` renames a label whose name is exactly a kind's or a
  priority's to its Stand-in name, where the new one does not exist yet.
  Forgejo keeps a renamed label on the Issues that carry it (read; the
  probe confirms it).

### Exclusive scopes

`tracker apply` sets Forgejo's exclusive flag on every label in the four
scopes, so the server holds an Issue to one state, one kind, one
priority, and one Close Reason.

- **What the flag does** (probed on 15.0.2): adding `scope/b` to an Issue
  that carries `scope/a` succeeds and removes `scope/a`, in one request
  and without a word. Forgejo's interface shows the add and no entry for
  the label it took off.
- **fjw does not depend on it.** Every Verb that sets one of these values
  adds the new label, reads the Issue's labels in that call's own
  response, and removes any other label of that scope still there. With the flag that is one
  request; without it, two. fjw never replaces an Issue's whole label
  set, which would undo a label someone else added in between. A run
  that stops between the two leaves two labels, which the reads report
  and the next write repairs.
- **Whether the server has the flag is read, not assumed.** 15.0.2 had
  it (probed). fjw does not branch on a version number: it looks for the flag in the
  server's own API description, which it already reads for the
  pull-request Verbs, and `orient` reports the server version and whether
  the flag is there. Whether the label create and edit calls accept it
  was not probed in 2026, and is the first thing the probe settles. On a
  server without it fjw works as above, alone.
- **A `/` inside a value.** A token keeps a `/` the name has, so a state
  named `In review/QA` gives `state/in-review/qa`, whose scope is
  `state/in-review`: the server no longer holds it exclusive of the other
  states. fjw still does, by the rule above. `orient` and `tracker plan`
  report such a name as a problem in the Tracker Schema on Forgejo.
- **A declared label that a person made exclusive.** Adding it would
  take another label of its scope off the Issue, without a word.
  `issue label add` reads the Issue's labels first and refuses (exit
  `2`) when the add would do that, naming the label that would go and
  `issue label remove`, so that a label is only ever removed by the Verb
  whose name says so.

`agent-tooling-f4d` (set and clear Forgejo's exclusive label flag) asked
for the flag on the label Verbs of the 2026-09-14 proposal. Those Verbs
are gone: labels are created by `tracker apply` from the Tracker Schema.
fjw sets the flag on its own four scopes and nowhere else. An owner who
wants an axis of the Issue Label Schema exclusive needs the Tracker
Schema to say so, which is a change to the schema that nobody has asked
for. Recommended:
close that Issue as superseded by this proposal.

### When the tracker lacks the place for a value

As on GitHub, so both forges answer alike:

- **The Tracker Schema can be read, and the Stand-in Label for a value it
  declares is missing.** The Verb refuses (exit `2`) and names
  `tracker apply`, which creates it. A Verb never creates a label on its
  own, since that is a change to the tracker's structure that an owner
  grants separately. The one exception is `human`, which
  `issue human-input request` creates when it is missing, as the grammar
  says.
- **The Tracker Schema cannot be read.** The ruling of 2026-11-25 stands
  ([How a Wrapper uses the schema](../use-issues/design.md#how-a-wrapper-uses-the-schema)).
  A Verb that names a kind, a priority, a state, or a Close Reason goes
  ahead when the repo already has the Stand-in Label for that token, and
  warns; otherwise it refuses, since nothing on the tracker can record
  the value.
- **A read filter that names a value whose label is missing** matches
  nothing, and warns. fjw never hands Forgejo a label name it has not
  found on the repo, because Forgejo drops an unknown name from a list
  filter and returns more than was asked for (read).

## What each Verb does on Forgejo

fjw stays a thin client over Forgejo's REST API, as the pull-request
Verbs are. Four rules hold for every Verb.

- **What a Verb reads first.** The repo (its default branch, the access
  Forgejo reports, whether dependencies are on), then only what the Verb
  needs: `TRACKER.md` from the default branch where it takes or reports a
  schema value, the repo's labels where it resolves one, and the Issue
  where it takes one. Forgejo has no call that returns several of these
  at once, so a write costs three or four reads before it. Nothing is
  cached between calls: a cache would have to be checked against the
  forge anyway, and a stale label list is how a label gets dropped.
- **An Issue is a number in `<repo>`, and never a pull request.** Forgejo
  numbers both from one series, and several issue routes act on a pull
  request given its number; the delete route deletes it. Every Verb that
  takes an Issue reads it first and refuses a pull request's number (exit
  `2`, naming the pull-request Verb to use), and a number that names
  nothing exits `3`
  ([design.md](design.md#invariants), "A number of the wrong kind"). An
  Issue in another repo cannot be named.
- **Labels go by ID.** fjw resolves every label name against the repo's
  labels and sends IDs, since filing takes IDs only (probed). Forgejo
  allows two labels of one name (probed); a name that two labels share is
  refused (exit `2`, naming both) until a person removes one.
- **Several requests, one call.** The rule is ghw's. A Verb that makes
  more than one write posts its marked comment first (for
  `issue create`, the Issue itself), and every later step can be repeated
  without harm. A run that stops part way exits `5`, says which steps
  landed, and says to run the same call again. The re-run is recognized
  by the key in the Issue's latest marked comment, before the check on
  whose Issue it is, and finishes without posting twice. Two Verbs have
  no such comment to look in: a filing is looked for by its key among
  the markers of the 30 Issues filed in the repo most recently, and
  `issue merge` keeps its key in the marker of the survivor's
  description. ghw looks among the open Issues its identity filed. fjw
  looks at every filer's, since it knows its own account only by a
  login it cannot check before it writes, and at closed ones too: an earlier filing that
  has since been closed is still the earlier filing, and the re-run
  names it and files nothing.

| Verb | What it does, in order | What it guarantees and refuses on Forgejo |
|---|---|---|
| `orient` | reads the repo, the server's version and API description, `TRACKER.md`, the labels | reports the schema with each value's token; that every value is a Stand-in Label, and which are missing; whether `blocked-by` can be used; the server version and whether it has exclusive labels; the identity and its access; the caller's Actor ID |
| `issue show` | per Issue: the Issue, its comments, its blockers, and the Issues it blocks | the Issue as the grammar lists it, with its parent and children ([Branch Issues on Forgejo](#branch-issues-on-forgejo)), its assignees, and a list of problems ([below](#issues-changed-outside-fjw)) |
| `issue list` | the Issues, filtered by label on Forgejo's side and by everything else in fjw; then per row its comments and its blockers | see [Claims](#claims) for what a row costs; pull requests are never listed; `--parent=` lists the parent's children |
| `issue search` | one search per line, bounded to `<repo>` and to Issues, open and closed | see [Search](#search) |
| `issue create` | look for an earlier run; file with the kind, priority, and state labels and the declared labels; add each blocker; with `--parent=`, add the new Issue as a blocker of the parent | refuses a missing required label, an undeclared label, a closed state, and a blocker or a parent that is not an Issue; fails if Forgejo dropped a label; the description carries the filer's marker, and with `--parent=` the parent's number |
| `issue comment add` | look for an earlier run; post | carries the marker; on a locked Issue Forgejo refuses an account without write access (exit `4`; read, and for the probe) |
| `issue comment edit`, `delete` | read the comment; edit or delete | see [Comments](#comments) |
| `issue claim` | read the Issue and its markers; post the claim; read again; set the state; assign | refuses a closed Issue and one another Actor holds (exit `2`); see [Claims](#claims) |
| `issue release` | post the note; set the state; unassign | only the caller's own claim; `any release` ends another's, and does nothing and succeeds when nobody holds the Issue |
| `issue move` | post the note; set the state | the state label swapped |
| `issue edit title` | one update | unmarked |
| `issue edit body` | read; update with the marker kept | Forgejo keeps a description's history in its interface, not in the API (probed) |
| `issue edit kind`, `priority` | the label swapped | unmarked |
| `issue label add`, `remove` | one request | refuses a Stand-in Label; `add` refuses an undeclared label, and one whose exclusive scope would take another label off the Issue; `remove` takes any label the Issue carries |
| `issue link add`, `remove` | read the Issue's blockers; one request | see [Links](#links) |
| `issue parent set`, `clear`, `create` | see [Branch Issues on Forgejo](#branch-issues-on-forgejo) | omitted by the grammar today; this proposal asks to build them on a dependency and the child's marker |
| `issue close` | read the Issue's blockers; post the reason; close; add the `close-reason/` label; remove the state label; unassign, where the claim it ends assigned | refused while an open Issue or pull request blocks this one, before anything is posted. The refusal names each open child, which is closed first or moved out with `issue parent clear`, and each other blocker with `issue link remove`; refuses `duplicate` and `superseded` where the schema declares them; on an Issue closed outside fjw it records the Close Reason and the reason |
| `issue reopen` | post the reason; set the state label; remove the `close-reason/` label; reopen | more authority than a close is the rule set's to give, not the Verb's |
| `issue duplicate`, `supersede` | read the blockers; post the reason, which names the other Issue; then as `issue close` | Forgejo has neither link, so the comment is the link, and its marker holds the other Issue's number; refused while a blocker is open |
| `issue merge` | read every other Issue's blockers; rewrite the survivor's description; then `issue duplicate`'s steps for each other Issue, with a reason fjw writes | refused before any write while any Issue it would close has an open blocker; checks every Issue it touches |
| `issue human-input request` | post the note; add `human`, creating it if it is missing; set the state; unassign, where the claim it ends assigned | the note ends the caller's claim if it holds one, and never another's |
| `issue human-input clear` | one request | unmarked |
| `issue delete` | read the Issue; delete | the read is what keeps it off a pull request; refuses (exit `4`) when the identity is not an admin of the repo, and says so |
| `tracker plan`, `apply`, `prune` | see [The tracker Verbs](#the-tracker-verbs) | |

Each `issue any` twin is built with its default Verb: the same code with
the check on whose Issue it is off and the warning on. Forgejo sees one
account either way.

No Verb posts more than one comment to an Issue it changes.

The order of a close and of a reopen is chosen for what a stop part way
leaves. A close changes Forgejo's own state straight after the reason,
so a close that Forgejo refuses has changed no label. A reopen changes
it last, so an open Issue always has a state label. Either way a stop
leaves a closed Issue with a label out of step, which the reads report
and the same call, run again, repairs. The one stop that leaves an open
Issue is a close that Forgejo refuses after fjw's own check passed, a
blocker added in between, say. The reason is then posted, and it has
ended the caller's claim: the failure says so, and the caller claims
again.

### Claims

A claim is a comment that carries the claimer's Actor ID, as on GitHub,
and who holds an Issue is worked out by the same shared code
(`agent-tooling-u9n.34`, shared code says who holds an Issue's claim on a
forge).

- **Who holds an Issue:** the author of the earliest claim that follows
  the Issue's latest claim-ending comment (a release, a request for a
  person's input by the holder, a close, or a reopen). A release does not
  delete the claim; it is a comment that ends it. Earliest is by the
  comment's creation time and then by its ID, as on GitHub. That
  Forgejo's comment IDs rise in the order the comments arrive is for the
  probe.
- **A claim is not atomic, so fjw checks twice.** It refuses when another
  Actor already holds the Issue, posts the claim, then reads again. If
  another Actor's claim got in first, the caller's holds nothing, and fjw
  says so and exits `2`. The second read narrows the race and cannot
  close it. Two sessions that share an Actor ID cannot be told apart.
- **A claim never expires,** and a close or a reopen made outside fjw
  leaves no marker, so a claim survives it. The reads give the holder and
  since when, and `issue any release` ends a stale one. Help says all of
  this.
- **A claim by the Actor that already holds the Issue** posts nothing and
  sets the state named, as on GitHub.
- **Assignees are routing** and hold nothing. A claim assigns the
  identity's login only when nobody is assigned, and records in its
  marker that it did. Whatever ends that claim through fjw (a release, a
  request for a person's input, a close) unassigns only then.
  `issue claim` warns when the Issue is assigned to another account,
  because a person claims by assigning themselves.
- **What listing costs.** Forgejo's list of Issues carries neither
  comments nor blockers, and it has no call that returns them for many
  Issues at once. So `issue list` reads the comments of each listed Issue
  that has any (the row's own count says which), and its blockers where
  the repo has dependencies on: up to two more requests per row. It
  applies every filter Forgejo can apply first (open or closed, and the
  labels that record state, kind, priority, and Close Reason), so the
  rows it pays for are the ones asked for. A pass over 200 open Issues is
  a few hundred requests to the owner's own server. The smoke check times
  it. If it proves too slow, the remedy is an index, and that is a
  change to propose then, with the numbers.
- **What `--limit=` saves.** The list itself is cheap: a request for
  every fifty Issues, each row with its labels. fjw reads all of it,
  puts the rows in priority order itself, with a row that has no
  priority or two of them last, and reads comments and blockers row by
  row only until it has the rows asked for. Where Forgejo applies every
  filter of the call, the length of the list says how many rows were
  left out. Where a filter is fjw's own (ready work, who holds
  the claim), fjw cannot say how many rows it left out, nor even that it
  left any, without reading them all. It says how many rows it did not
  examine, which is the most that could have been left out
  ([Changes to the grammar](#changes-to-the-grammar)).

Rejected: a `claimed` Stand-in Label as that index now (ADR 0033 gives
Stand-in Labels to the schema's values and the waiting mark, a label can
go stale against the comment it summarizes, and the cost is not yet
measured); an assignee as the holder (a person may be assigned for months
without advancing anything).

### Comments

A comment's ID is a number unique across the repo, and the routes that
take one carry no Issue number (read). So `<issue>` in
`issue comment edit` and `delete` is a check fjw makes:

- It reads the comment first. An ID that names no comment exits `3`.
  Forgejo keeps an Issue's timeline events (a label added, a close) in
  the same series as its comments, and an ID that names one of those is
  refused the same way.
- A comment that belongs to another Issue exits `2` and names the Issue
  it belongs to. A comment on a pull request is refused like any pull
  request's number.
- Both Verbs refuse a comment that fjw wrote for another Verb (a claim, a
  note, a reason), and without `any` one the caller did not write.
- An edit keeps the author's marker and adds the editor.

### Links

Forgejo's one native link is a dependency: one Issue blocks another, and
Forgejo refuses to close the blocked one while the blocker is open. It
exists only where the repo has dependencies turned on.

- **`blocked-by` is the only link type,** as the grammar's table already
  says. `issue link add` and `remove`, and `--blocked-by=` at filing,
  refuse (exit `2`) on a repo with dependencies off, and say that an
  admin turns them on in the repo's settings. `orient` and `tracker plan`
  report it.
- **A new link's other end is an Issue in `<repo>`.** Forgejo also lets
  an Issue depend on a pull request, or on an Issue in another repo.
  fjw adds neither: ready work is defined over Issues, and a Permission
  rule pins one repo. `issue link remove` does take a pull request's
  number as the other end, because a person can add that link in
  Forgejo's interface and the Issue cannot be closed until it goes.
- **A child is a blocker of its parent, and is not a link.** The reads
  give it as the parent's child and leave it out of the parent's links.
  `issue link remove` refuses it (exit `2`) and names
  `issue parent clear`
  ([Branch Issues on Forgejo](#branch-issues-on-forgejo)).
- **A blocker fjw did not add still blocks.** The reads report every
  blocker Forgejo holds, say which are pull requests or in another repo,
  and count an open one against ready work, since Forgejo will refuse the
  close either way.
- **A blocker in another repo is a person's to remove,** in Forgejo's
  interface: an Issue ID on fjw is a number in `<repo>`, so the Verb
  cannot name it. A close refused over one says so.
- **Adding a link that exists, and removing one that does not, do nothing
  and succeed.** fjw reads the Issue's blockers first, so it never sends
  the repeat that Forgejo answers with a server error (read). A link
  from an Issue to itself, and one to an Issue that this one already
  blocks, are refused (exit `2`). fjw does not look for a longer circle,
  which would cost a read for every Issue along it; the Issues in one
  all read as blocked, and each names its blocker.
- **No non-blocking link is emulated.** The duplicate and supersede Verbs
  record the other Issue in a comment because each is a close that must
  carry a reason anyway. A `relates-to` made the same way could not be
  removed without deleting a comment, and would cost a comment read to
  list. An agent that wants to relate two Issues says so in a comment,
  and Forgejo shows the mention on both.

### Search

Forgejo's own search covers titles, descriptions, and comments. It reads
a query as more than words: a quoted phrase, a leading `+` or `-`, and
filter words such as `is:closed`, which override the open-or-closed
setting of the request (read).

- **A line is plain words,** by the rule ghw uses: letters and digits,
  with `_`, `.`, `-`, and `/` allowed inside a word. Anything else is
  refused (exit `2`): a colon, a quote, a parenthesis, a leading `+` or
  `-`. So no line can reach a filter.
- **One request per line,** since Forgejo takes one query a call. A call
  takes at most 20 lines and returns at most 50 hits, and says when it
  cut either.
- **A hit shows the lines of the title and description that hold a word
  of the query,** which fjw finds itself, since Forgejo returns the Issue
  and not the match. Where none does, the hit says the match was in a
  comment or was a loose one.
- **Help says what "best effort" means here:** bare words match loosely,
  how loosely depends on how the server's search is set up, and a new
  Issue may not be found until the server has indexed it.

### Issues changed outside fjw

A person, or a merged pull request, can close an Issue or change a label
in Forgejo's interface, and nothing there keeps the Stand-in Labels in
step: a closed Issue keeps its state label and gets no Close Reason.
fjw's reads never guess. Each Issue in `issue show` and `issue list`
carries a `problems` list, empty when all is well, as ghw proposes for
GitHub:

| What fjw finds | What it reports |
|---|---|
| open, no state label | state null; "no state recorded" |
| open, two state labels | state null; both named |
| open, with a `close-reason/` label | the state as recorded; "carries a Close Reason while open" |
| closed, no `close-reason/` label | Close Reason null |
| closed, with a state label | "recorded as open while closed" |
| two kind or two priority labels, or none | the value null; the labels named |
| a Stand-in Label for a value the schema no longer declares | the value null; the label named |
| assigned to the identity's account by a claim that has since ended | "assignee left by an ended claim" |
| a blocker that is a pull request, or in another repo | the link, marked as such |
| a marker that names a parent the Issue does not block | the parent as named; "not recorded as a blocker of its parent" |

`issue list` reports every row but the last, which would cost a request
a row; `issue show` reports them all.

A Verb that sets a value repairs it: a state swap leaves exactly one
state label, a Verb that sets a state on an open Issue takes a leftover
`close-reason/` label off, and `issue close` on an Issue that is already
closed records the Close Reason and removes the stale state label, as
the grammar says.

### What Forgejo answers that misleads

Each of these is an answer fjw must not pass on as it stands:

| Forgejo's answer | What is true | What fjw does |
|---|---|---|
| a new Issue, created, with no labels | the grant is Read, and the labels were dropped | refuses before the write; compares after it |
| a list wider than asked for | a label name in the filter is not on the repo | resolves every label before it asks |
| "not found" on a dependency route | the Issue exists (fjw has read it), so dependencies are off or the grant is too weak | exit `2` where the repo has dependencies off; exit `4` otherwise |
| a server error on a link | the link is already there | reads the blockers first; the repeat is never sent |
| "not found" for a repo | the repo is missing, or the account cannot see it | exit `3`, naming both, as the pull-request Verbs do |
| a close refused | an open Issue or pull request blocks this one | checks the blockers first, and refuses with their numbers |

## Branch Issues on Forgejo

Forgejo has no sub-issues, so the grammar omits `issue parent set`,
`clear`, and `create` on fjw. It does not omit `--parent=` on
`issue create` and `issue list`, and it says nothing of what fjw's reads
report. Left there, fjw would report no parent and no children, every
Issue would have no open children, and a Branch Issue would read as
ready work while its children are open. The handed-over question is what
to do about that.

**Recommended: fjw builds the parent Verbs.** The grammar's test for an
omission is that the platform makes the operation impossible
([ADR 0029](../../adr/0029-the-issue-verb-grammar-is-the-same-on-every-platform-unless-that-is-impossible.md),
the issue Verb grammar is the same on every platform unless that is
impossible). It is not impossible on Forgejo. It takes two records,
which fjw keeps together:

- **A dependency: the parent is blocked by the child.** Forgejo then
  refuses to close the Branch Issue while a child is open, which is the
  skills' rule, and a Branch Issue with an open child is out of ready
  work by the rule that already covers every blocker.
- **The parent's number in the marker of the child's description.** It
  is what tells a child from any other blocker, holds a child to one
  parent, and lets a child's own read name its parent.

What each Verb does with them:

| Verb | What it does, in order | Notes |
|---|---|---|
| `issue create --parent=` | files the child with the parent's number in its marker; adds the child as a blocker of the parent | checks nothing about the parent, and warns when another Actor holds it, as the grammar says |
| `issue parent set` | removes the child from its old parent's blockers, if it has one; adds it to the new parent's; rewrites the child's marker | checks the child only, as the grammar says; the marker records the caller as the description's last editor |
| `issue parent clear` | removes the child from the parent's blockers; rewrites the child's marker | a child with no parent: nothing to do, and succeeds |
| `issue parent create` | files the parent; then `issue parent set`'s steps for each Issue named | checks each Issue named |
| `issue list --parent=` | reads the parent's blockers, which Forgejo returns whole in one request (read), and keeps the ones whose marker names it | then the other filters |
| `issue show` | the parent from the Issue's own marker; the children from its blockers | reads what the Issue blocks, so a named parent that the Issue does not block is a reported problem |

- **The marker is written last,** except at a filing, where the Issue is
  the first write. So a run that stops part way leaves the marker naming
  what the same call, run again, has still to finish, and every step can
  be repeated without harm.
- **`issue list` gives a row's parent as its marker names it,** and does
  not check it against the parent's blockers, which would cost a request
  a row. `issue show` checks.
- **What a person can undo in Forgejo's interface.** Rewriting the
  child's description can drop the hidden line: the child then reads as
  an ordinary blocker of the Branch Issue, which keeps ready work and
  the refused close right and loses only the name. Removing the
  dependency leaves a marker that names a parent the child does not
  block, which the reads report and `issue parent set` repairs.
- **A child filed outside fjw** is an ordinary blocker until
  `issue parent set` names it.
- **The parent Verbs are a second writer of descriptions.** Forgejo does
  not check that a description is unchanged since it was read (read).
  So `issue parent set` can overwrite a rewrite the child's holder made
  in between, and the holder's `issue edit body` can write the old
  marker back, which leaves the child an ordinary blocker. The grammar
  already warns of this for `issue edit body`. Every Verb that rewrites
  a description reads it immediately before the write, which narrows
  the race and cannot close it. It then compares the marker in
  Forgejo's answer with the one it sent, which catches only a write
  that lands as this one does. Where the marker differs, the Verb exits
  `5`, says that another writer changed the description as this call
  wrote it, and says to read the Issue before running the call again.
  Help says all of this.
- **A filing with `--parent=` that stops before the dependency** leaves
  a child that names a parent it does not block, so the parent looks
  childless, and ready, until the call is run again. Only `issue show`
  on the child reports it. The exit `5` says so.
- **An Issue is never its own parent,** nor the parent of its own
  parent: `issue parent set` refuses both (exit `2`). As with links, a
  longer circle is not looked for.
- **It needs dependencies turned on in the repo.** Where they are off,
  the parent Verbs and `--parent=` refuse (exit `2`) as the link Verbs
  do, and `orient` says so.
- **Setting a parent carries the Actor ID on fjw,** since it rewrites a
  description. ADR 0035 leaves a parent unmarked where the write leaves
  no text, as on GitHub.

This is a change to the grammar's ratified omission, and is the
maintainer's to ratify
([Changes to the grammar](#changes-to-the-grammar)).

**If the maintainer keeps the omission,** fjw also omits `--parent=` on
`issue create` and `issue list`, reports no parent and no children, and
the skills tell a session on Forgejo to record a child by hand: file it,
then `issue link add <where> blocked-by <parent> <child>`, and list the
children in the Branch Issue's description. That is what the grammar
ruled out for every other compound operation, a procedure composed in
the skills from simple Verbs, and it has gaps the Verbs above do not:

- the second call changes the Branch Issue, so it checks the Branch
  Issue, which reverses the grammar's rule that putting an Issue under a
  parent never checks the parent. A session that finds work under a
  Branch Issue another Actor holds cannot record it without a twin;
- a child cannot name its parent, and nothing tells a child from any
  other blocker except a description kept by hand;
- a blocking link is graded a change, so a rule set that asks for
  `blocked-by` asks once per child.

Rejected: a Stand-in Label per Branch Issue (`parent/<number>`, on an
exclusive scope). ADR 0033 gives Stand-in Labels to the values a Tracker
Schema requires and to the waiting mark, every Branch Issue would add a
label to the list people pick from, and Forgejo would still let the
Branch Issue close over open children.

## The tracker Verbs

fjw has no label Verbs of its own today, so these replace nothing. They
follow ghw's label sync, whose rules stand
([ghw design](../ghw/design.md#following-the-tracker-schema)): the schema
is read from the default branch, and a destructive change needs every
section it derives from complete. There is no board, so the `tracker`
Verbs act on the repo's labels alone, and fjw omits the Verb ghw proposes
for creating one.

- **`tracker plan <where>`** reports every difference between the repo's
  labels and the Tracker Schema: labels and Stand-in Labels to create, to
  rename, and to bring to their declared colour and description; the
  exclusive flag to set; an archived label the schema declares; labels
  the schema does not declare, each with how many Issues and how many
  pull requests carry it; two labels of one name; Stand-in Labels for
  values the schema dropped, with the Issues that carry them; and whether
  dependencies are off. The counts come from Forgejo's own list filtered
  by one label, so `plan` reads no Issue to make them. Where
  ghw's flag for reading the schema from another branch is ratified, fjw
  honours it.
- **`tracker apply <where>`** makes the changes that remove nothing. It
  creates and updates declared labels and Stand-in Labels (`human`
  included), sets the exclusive flag on the four scopes, renames the
  labels an owner made by hand, and brings an archived declared label
  back into use.
- **`tracker prune <where>`** deletes the labels the schema does not
  declare, and the Stand-in Labels of values the schema dropped. It
  deletes one of those only when no Issue carries it. While an open
  Issue carries one, `prune` refuses (exit `2`) before it deletes
  anything, naming each Issue and the call that moves it
  (`issue any move`, or an edit Verb). A closed Issue keeps the label of
  a dropped value, whichever kind of value it is: the label is left in
  place, and `plan` goes on reporting it. A Stand-in Label means nothing on a pull request, so one
  that only pull requests carry is deleted.
- **Labels are shared with pull requests.** Forgejo has one set of labels
  for both, so deleting a label takes it off every pull request that
  carries it. The Tracker Schema is the repo's whole list of labels, as
  it is on GitHub, where labels are shared the same way: a label that
  pull requests need is declared there, and `tracker plan` shows the
  count before anyone approves a prune.
- **An organization's labels** show on every repo of the organization and
  are not the repo's to change. fjw resolves a declared label against
  them as well as the repo's own, never edits or deletes one, and reports
  one that differs from the schema as the organization's. Where the
  token cannot read them, fjw works from the repo's labels and says so.
- **What is not a label.** Turning dependencies on is a repo setting that
  takes an admin. `tracker plan` reports it, and `tracker apply` leaves
  it to the owner.

## Changes to the grammar

None is ratified. The grammar lists them under
[Proposed changes, not yet ratified](../verb-grammar/proposal.md#proposed-changes-not-yet-ratified).
ghw's and bdw's scopings list theirs in a section of the same kind, each
on its own branch, and the sections meet on `main`.
`agent-tooling-u9n.38` (the grammar and the shared Verb table take the
changes fjw's scoping proposed) folds in the ones the maintainer
ratifies. Every Issue below that builds on one of them waits on it.

The rule each change touches, as it stands: a Wrapper departs from the
shared form only where its platform makes that form impossible; a flag a
platform cannot honour is refused with a reason and never ignored; and an
omission is agreed in the grammar first, in "What differs by platform",
which a test holds the shared Verb table to.

| # | What it changes | Today | Proposed | Why, in one case |
|---|---|---|---|---|
| 1 | fjw's parent Verbs | fjw omits `issue parent set`, `clear`, and `create`, because Forgejo has no sub-issues, and omits no flag, so the shared parser accepts `--parent=` on fjw | fjw builds all three, and `--parent=` on `issue create` and `issue list`: the child is a blocker of its parent and names the parent in its marker, only where the repo has dependencies on. The grammar's sentence on unmarked writes then says that setting a parent is unmarked on ghw and marked on fjw, where it rewrites a description. If the omission is kept instead, fjw also omits `--parent=` on both Verbs | a Branch Issue on Forgejo whose children are open reads as ready work, since fjw reports no children; and `fjw issue create … --parent=12` parses, with nothing to do with it |
| 2 | How a Stand-in Label is named | the grammar fixes `human` only; ghw proposes `<what>:<token>` for every Wrapper | `<what>/<token>` for every Wrapper; or, if the colon is kept for Beads and GitHub, a separator the shared function takes | with `state:in-review` Forgejo lets an Issue carry two states; with `state/in-review` it takes the old one off itself |
| 3 | fjw's cell for `issue claim` | "as ghw", which today reads "listing claims costs a read per Issue" and which ghw proposes to change | as ghw for the claim itself (read again after posting, the earliest stands, never expires); listing reads the comments of each listed Issue that has any | ghw's proposed cell says listing costs no read per Issue, which is true of GitHub's API and not of Forgejo's |
| 4 | fjw's cell for `issue link` types | `blocked-by` | `blocked-by`, only where the repo has dependencies on; a new link's other end is an Issue in the same repo; `issue link remove` also takes a pull request's number as the other end | a person makes an Issue depend on a pull request in Forgejo's interface, Forgejo then refuses the close, and no Verb could take the link off |
| 5 | fjw's cell for `issue close` | refused while an open Issue blocks this one | refused while an open Issue or pull request blocks this one | the same Issue: help should say before the call what will refuse it |
| 6 | fjw's cell for `issue search` | "Forgejo's search, which also covers comments" | that, and: one request per line, and bare words match loosely | an agent that searches for `token` and gets `tokens` and `taken` needs to have been told |
| 7 | fjw's cell for the `tracker` Verbs | "labels, which Forgejo shares with pull requests; there is no board" | that, and: an organization's labels are reported and never changed; fjw omits the Verb that creates a board, if ghw's is ratified | `tracker prune` on a repo in an organization must not try to delete the organization's `good first issue` |
| 8 | What a read's `labels` holds | not said | the labels that are not Stand-in Labels; a Stand-in Label shows only as the value it records | a row that lists `state/needs-triage` beside `state: needs-triage` invites `issue label remove` on it, which is refused |
| 9 | What a list cut short says, on fjw | it says so, and says how many rows it left out | under a filter Forgejo cannot apply (ready work, who holds the claim), it says how many rows it did not examine, which is the most it could have left out | `issue list --ready=yes --limit=5` on 300 open Issues would read the comments and blockers of all 300 to print one number |

fjw's cell for `issue release` stays "as ghw". fjw takes ghw's proposed
read fields (assignees, and the list of problems) as they are ratified,
and proposes no Verb of its own.

## Shape of the code

- **One command, `cli/fjw`,** beside the `fjw-pr-*` executables. What
  those do does not change; the one change under them is the reader of
  the config file ([Forge identity](#forge-identity)). `fjw` joins the shared Verb table as
  [the grammar's design](../verb-grammar/design.md#how-a-wrapper-joins)
  says: a handlers module named in the table, with every Verb not built
  yet listed against the Issue that builds it, so the coverage test holds
  fjw from the first change on.
- **The Forgejo library grows beside `pulls`:** the repo and its
  `TRACKER.md`; the labels, with names always resolved to IDs; the Issues
  and their comments, with the check that a number names an Issue and not
  a pull request; the dependencies; and the named identities in `config`.
  The closed Issue that first planned this library
  (`agent-tooling-1vr.2`, fjw issue and label library) is the source for
  the first three.
- **Exit codes** are the six-code
  [Exit-code contract](../../index.md#exit-code-contract) from the start,
  as the pull-request Verbs already follow it.

What fjw needs from shared code, all of it on `main` before the fjw
Issue that uses it:

| Shared code | Issue | First fjw Issue that needs it |
|---|---|---|
| The Verb table, its test, the token function, the argument parser | `agent-tooling-u9n.29`, landed | `agent-tooling-1vr.7` |
| Dispatch to a Verb, usage errors, and help pages from the table | `agent-tooling-u9n.32`, landed | `agent-tooling-1vr.7` |
| One reader for the TOML subset with tables | `agent-tooling-u9n.35` | `agent-tooling-1vr.8` |
| The name of a Stand-in Label, from one shared function | `agent-tooling-u9n.36` (ghw's changes, which bring the function), `agent-tooling-u9n.38` (fjw's, for the separator and the parent Verbs) | `agent-tooling-1vr.9`, since `orient` reports which Stand-in Labels exist |
| Writing and reading the Actor ID marker, its key, and the pair that names a parent | `agent-tooling-u9n.33` | `agent-tooling-1vr.12` |
| Who holds a claim on a forge, and whether an Actor ID is the fallback | `agent-tooling-u9n.34` | `agent-tooling-1vr.12` |
| An Issue's values and its problems, read from its Stand-in Labels | `agent-tooling-u9n.39` | `agent-tooling-1vr.12` |

The last is new with this scoping. Reading an Issue's labels into its
kind, priority, state, Close Reason, and problems is the same work on
Forgejo, on GitHub where no board is linked, and for two of the values on
Beads, and the problems must be worded alike on all three.

`agent-tooling-u9n.33` to `agent-tooling-u9n.35`, and the new one, belong
to no platform and land on `main`, each in a session the tech lead
session routes. A Wrapper's session that reaches one not yet built says
so to the tech lead session, and does not build it inside the Wrapper's
own change.

## What changes in fjw's design

[design.md](design.md) is written for the pull-request Verbs. Four of
its invariants are worded for them alone, and the Issue that rewrites
the docs (`agent-tooling-1vr.25`) rewords them for both sets of Verbs:

| Invariant today | What it becomes |
|---|---|
| Every operation acts as the deployment's machine account, never the human user | every operation acts as the Forge identity the call names, which may be a person's own account that the person registered (ADR 0018) |
| Read Verbs print Forgejo's own API JSON | the pull-request reads still do; the reads of the grammar print the fields the grammar lists, the same on every Wrapper |
| Multi-line text only by file; a pull request's title is an argument | on the Verbs of the grammar all free text travels by file, a title included |
| The discriminating tokens sit in fixed leading positions, and nothing of scope is a flag in the tail | holds: the Verb, the repo, the identity, and every closed-set value are positionals, in the shared Verb table's order; the flags after them are the grammar's optional filters and fields, and an unknown one still exits `2` |

## The rulings of 2026-10-24

The maintainer ruled six things for the proposal of 2026-09-14, and
`agent-tooling-1vr` asks that this proposal carry them or say what
changed. Two stand, and four change with the Tracker Schema and the
grammar, which are the maintainer's to confirm:

| Ruling | What becomes of it | Why |
|---|---|---|
| A number positively identified as the other kind exits `2` and names the sibling Verb; a number that names nothing exits `3` | stands, as the second rule of [What each Verb does on Forgejo](#what-each-verb-does-on-forgejo) | |
| Listing takes the state as a keyword in a fixed position, with labels after it | overtaken: the grammar makes every filter a flag (`--state=`, `--label=`) | one form on every Wrapper |
| An unknown label on any Verb that takes one exits `3`, named, and is never created | changes to exit `2`, and is still never created: a label the Tracker Schema does not declare is refused by the shared token function, as any value outside a closed set is; a declared one that the repo lacks is refused and names `tracker apply` | the schema made labels a closed set, and a value outside a closed set is a call to fix. `human` is the one label a Verb creates, as the grammar says |
| Creating a label whose name exists exits `2`, even when nothing differs | gone with the Verb: no Verb creates one label. `tracker apply` brings the repo's labels to the schema, and a label that is already right is left alone | labels come from the Tracker Schema |
| Exclusive labels are a separate follow-on (`agent-tooling-f4d`) | changes: fjw sets the flag on its own Stand-in Labels, and that Issue is recommended closed ([Exclusive scopes](#exclusive-scopes)) | ADR 0033 made one state per Issue fjw's to guarantee |
| fjw imposes the behaviour wanted whatever Forgejo's API does underneath, and never reports success when a label was dropped | stands ([What the identity is granted](#what-the-identity-is-granted); [What Forgejo answers that misleads](#what-forgejo-answers-that-misleads)) | |

## Rollout

- **Nothing is replaced.** fjw has no issue Verbs to move off, so there
  is no old set to keep beside the new and no repo that two sets could
  write at once. The pull-request Verbs do what they did, on the new
  config reader.
- **A canonical rule set** ships as `skills/use-forgejo/rules.json`, in
  the shape of `skills/use-bd/rules.json`, with the repo and the identity
  as placeholders a consumer fills in, and a test that every Verb help
  lists is placed by it. Its tiers follow ghw's, to be reviewed where it
  is built:
  - allowed: help, `orient`, the reads, `issue create`,
    `issue comment add`, the claim, release, and move, the edits and
    labels of the caller's own Issues, `issue close` with `done`,
    `issue duplicate`, `issue supersede`, the waiting mark, and
    `tracker plan`;
  - asked: every `issue any` Verb, `issue reopen`, `issue delete`,
    `issue merge`, the comment edit and delete, adding a `blocked-by`
    link, `issue close` with each other Close Reason, `tracker apply`,
    and `tracker prune`.

  Removing a link is allowed: it can only put an Issue back into ready
  work. A close is granted by one rule per Close Reason, each pinning
  its token, since a broad rule that asked for every close would ask for
  `done` as well. The parent Verbs go where ghw's rule set puts them,
  with one thing to weigh when the rule set is built: on Forgejo
  `issue parent set` adds a blocker to the parent, and adding a
  `blocked-by` link is asked.
- **The platform's change to `main`** carries the Verbs, the rule set,
  the skills (`use-forgejo`, `skills/setup-issue-tracker/forgejo.md`, and
  the Forgejo lines of `create-issue`, `work-issue`, and
  `breakdown-issue`), and the fjw project's docs rewritten as living
  docs.
- **Two sessions need a live server and the maintainer.** No agent
  creates a repo on a forge, so each starts by telling the tech lead
  session that it needs one.
  - **A probe, early** (`agent-tooling-1vr.27`), on a throwaway repo the
    maintainer creates: the account under a Read grant, a Write grant,
    and an Admin grant in turn, dependencies turned on, and, for the
    questions about teams and an organization's labels, a repo in an
    organization with a team that holds Write on issues alone and one
    that holds Write on pull requests alone. It runs
    calls against Forgejo's API through fjw's existing library, with a
    token of the scopes proposed here, which the maintainer arranges. It
    changes no Verb, and writes what it finds into this proposal and
    [design.md](design.md).
  - **A smoke check, last** (`agent-tooling-1vr.26`), before the change
    to `main`: every Verb once, on a throwaway repo with an identity
    registered for it. It then marks this proposal `final`.
- **After it, per consumer:** the owner registers the identities and
  gives the account access, a session writes the repo's rules from the
  rule set, and the owner approves `tracker apply`. Which repos those are
  is the maintainer's to list.

## The Issues this becomes

Filed under `agent-tooling-1vr`, in the order they are to be done, which
is not the order of their IDs. Each is one session's work and lands as
one change into `integrate/grammar-fjw`, except the probe and the smoke
check, which are attended and change documents only.

| Order | Issue | Outcome |
|---|---|---|
| 1 | `agent-tooling-1vr.7` | `fjw` runs as one command with `help`, and refuses what the grammar refuses |
| 2 | `agent-tooling-1vr.27` | A live probe settles what this proposal could not learn about Forgejo |
| 3 | `agent-tooling-1vr.8` | Every `fjw` call acts as a named Forge identity from Machine Config |
| 4 | `agent-tooling-1vr.9` | `fjw orient` reports the schema's tokens, the Stand-in Labels, the server, the identity, and the Actor ID |
| 5 | `agent-tooling-1vr.10` | `fjw tracker plan` and `apply` bring a repo's labels and Stand-in Labels to its Tracker Schema |
| 6 | `agent-tooling-1vr.11` | `fjw tracker prune` deletes what the schema does not declare, and only once no Issue loses a value |
| 7 | `agent-tooling-1vr.12` | `fjw issue show` returns an Issue whole, with its claim and its problems, and refuses a pull request |
| 8 | `agent-tooling-1vr.13` | `fjw issue list` enumerates by every filter, ready work included |
| 9 | `agent-tooling-1vr.14` | `fjw issue search` finds Issues by plain words from a file |
| 10 | `agent-tooling-1vr.15` | `fjw issue create` files with kind, priority, and state in one call that never loses a label |
| 11 | `agent-tooling-1vr.16` | `fjw issue comment add`, `edit`, and `delete` |
| 12 | `agent-tooling-1vr.17` | `fjw issue claim`, `release`, and `move` |
| 13 | `agent-tooling-1vr.18` | `fjw issue close` and `reopen` carry the Close Reason |
| 14 | `agent-tooling-1vr.19` | `fjw issue edit` and `issue label` |
| 15 | `agent-tooling-1vr.20` | `fjw issue link` records a blocker as a Forgejo dependency |
| 16 | `agent-tooling-1vr.28` | `fjw issue parent set`, `clear`, and `create` put an Issue under a Branch Issue |
| 17 | `agent-tooling-1vr.21` | `fjw issue duplicate`, `supersede`, and `merge` |
| 18 | `agent-tooling-1vr.22` | `fjw issue human-input` and `issue delete` |
| 19 | `agent-tooling-1vr.23` | A canonical Permission rule set for fjw ships with `use-forgejo` |
| 20 | `agent-tooling-1vr.24` | The skills name fjw's Verbs, and say what a Branch Issue is on Forgejo |
| 21 | `agent-tooling-1vr.25` | The fjw docs describe the issue and tracker Verbs as built |
| 22 | `agent-tooling-1vr.26` | The Verbs pass a live smoke check on a throwaway Forgejo repo |

The maintainer asked on 2026-11-13 that the work be cut by moment and not
by layer: the filing Verbs, then claim and close, then labels and setup.
Each Issue above is a moment: a Verb or a small family, with its help,
its tests, and its docs. The order differs in one way. `orient` and the
`tracker` Verbs come first, because every Verb that sets a value refuses
on a repo whose Stand-in Labels do not exist, so nothing after them could
be tried without them.

- **What waits on the maintainer.** The first two Issues wait on no
  ruling here: one builds the grammar's ratified form, and the probe's
  answers bear on the rulings. Every other Issue waits on this
  proposal's ratification: the identity Issue is blocked by
  `agent-tooling-u9n.25`, which stays open until then, and the rest
  follow it. The Issues from `orient` on also wait on the Issues that
  fold the ratified changes into the grammar.
- **What each Issue carries of a parent.** `--parent=` on
  `issue create` and `issue list`, and the parent and children in
  `issue show`, are built with those Verbs, as ratified. The sixteenth
  Issue builds the three parent Verbs, and is closed unbuilt if the
  maintainer keeps the omission.
- **Which Issue builds what several share.** Once `issue show` has
  landed, several Issues are ready at once, and the dependencies keep
  any two from building the same piece. `issue create` builds the
  write of a dependency, which `issue link` and the parent Verbs take
  from it. `issue comment` builds the check on whose Issue it is, which
  every later default Verb takes. `issue claim`, `release`, and `move`
  build the swap of a label within a scope, which `issue edit` takes.
  `issue edit body` builds the rewrite of a description that keeps its
  marker, which `issue merge` and the parent Verbs take.
- **What the docs Issue does that the others do not.** Each Verb's Issue
  keeps the fjw Status row and the Known gaps true as it lands. The docs
  Issue rewrites [design.md](design.md) to hold this proposal's design
  as the living one, with the invariants
  [above](#what-changes-in-fjws-design), and retires what only the
  pull-request Verbs' design said.

`agent-tooling-1vr.6` (the shipped pull-request Verbs exit 2, not 3, on
an Issue's number) waited on this scoping only for the names of the
sibling Verbs its messages point to. They are the grammar's:
`fjw issue show` for the Verbs that read a pull request or its comments
and reviews, `fjw issue comment add` for `fjw-pr-comment`, and
`fjw issue close` for `fjw-pr-close`. It is best done once those three
exist, so that no message names a Verb that is not there.

## What a live server must settle

The probe (`agent-tooling-1vr.27`) answers what only a live server
shows, before the Verbs that depend on the answers are built:

- the server version in use, whether the label create and edit calls
  accept the exclusive flag, that an exclusive label still replaces, and
  whether a scoped label can be removed by name;
- what Forgejo reports as the identity's access under a collaborator's
  Read and Write grants and under a team that holds Write on issues
  alone, whether a collaborator's access really is one level for the
  whole repo, and whether an update of a label that changes nothing
  tells a grant that can write labels from one that cannot;
- which token scopes the label routes and an organization's labels need;
- that a hidden line in a description or a comment comes back from the
  API as written;
- that comment IDs rise in the order the comments arrive, that the
  account's own comment can be edited and deleted under Read, and
  whether a locked Issue refuses a comment from an account with Write;
- the dependency routes: what Forgejo answers with dependencies off,
  under a grant too weak, for a repeated link, for a pull request or an
  Issue in another repo as the blocker, and when a close is refused;
  that a list of blockers returns each Issue whole, its description
  included, and whether it is paged; and that the route which lists
  what an Issue blocks answers as the one for its blockers does;
- the comment routes: what a read of a timeline event's ID returns, and
  whether a deleted comment leaves a trace;
- the search: which operators the version in use reads, how loosely bare
  words match, how results are ranked, and how long a new Issue takes to
  be found;
- that a renamed label stays on its Issues, and that a label can be set
  on a closed Issue;
- that an assignee is set under a Write grant and refused or dropped
  under Read, and that a write's answer names the account that made it;
- what Forgejo answers when an account that is not an admin deletes an
  Issue.

The smoke check (`agent-tooling-1vr.26`) runs every Verb once, and
measures the one thing the probe cannot: how long `issue list` takes
over a repo of a few hundred Issues.

## The handed-over questions, and where each is answered

The scoping Issue lists what the grammar's paper checks handed to fjw.
Each is answered in the section named.

| Handed over | Answered in |
|---|---|
| What the Forge identity is granted | [What the identity is granted](#what-the-identity-is-granted) |
| Labels silently dropped | [What the identity is granted](#what-the-identity-is-granted); [What Forgejo answers that misleads](#what-forgejo-answers-that-misleads) |
| A close refused while a blocker is open | the `issue close`, `duplicate`, `supersede`, and `merge` rows of [What each Verb does on Forgejo](#what-each-verb-does-on-forgejo) |
| Exclusive scoped labels, a `/` in a value, a Close Reason's colour, the server version | [Stand-in Label names](#stand-in-label-names); [Exclusive scopes](#exclusive-scopes); the version in use is for the [probe](#what-a-live-server-must-settle) |
| The comment ID | [Comments](#comments) |
| The pull-request index guard | the second rule of [What each Verb does on Forgejo](#what-each-verb-does-on-forgejo) |
| Search lines are parsed | [Search](#search) |
| No projects API; labels shared with pull requests | [The tracker Verbs](#the-tracker-verbs) |
| Answers that mislead | [What Forgejo answers that misleads](#what-forgejo-answers-that-misleads) |
| Listing claims and ready work costs a read per Issue | [Claims](#claims) |
| No parent Verbs | [Branch Issues on Forgejo](#branch-issues-on-forgejo) |
| Link types | [Links](#links) |
| Issues closed outside fjw | [Issues changed outside fjw](#issues-changed-outside-fjw) |
| `design.md` rules out an `orient` Verb | `design.md` now points here; `agent-tooling-1vr.9` builds it |
| A write that carries no text | ADR 0035, ruled under `agent-tooling-u9n.28`; [The Actor ID marker](#the-actor-id-marker) |
| `orient` before a Forge identity is registered | [Forge identity](#forge-identity) |
| Whether fjw omits `--parent=` (asked by the session that built the shared Verb table) | [Branch Issues on Forgejo](#branch-issues-on-forgejo): built, or omitted if the maintainer keeps the parent Verbs omitted; change 1 of [Changes to the grammar](#changes-to-the-grammar) |
| Where the identity list lives | [Forge identity](#forge-identity) |
| What becomes of `agent-tooling-f4d` | [Exclusive scopes](#exclusive-scopes) |

## Alternatives ruled out

Beside the ones under each section:

- **Branching on the server's version number.** Forgejo ships a major
  version a quarter, and fjw already reads the server's API description
  to see what it takes.
- **Filing with no labels, then adding them.** It would make the drop
  under a Read grant loud, at the price of an Issue that exists for a
  moment with no kind, priority, or state, and stays that way when the
  second call fails.
- **Replacing an Issue's whole label set** to swap a state in one
  request. It undoes any label added between the read and the write.
- **Caching the Tracker Schema or the labels on the machine.** A stale
  copy is wrong in the way that matters most, and checking it costs the
  request it was meant to save.
- **A second Forgejo host per identity.** One host is an invariant of
  fjw's design, and no consumer has two.
- **Building the issue Verbs as more `fjw-*` executables.** The grammar
  settled that each Wrapper is one command
  ([ADR 0028](../../adr/0028-each-wrapper-is-one-command-whose-words-name-the-operation.md)).
- **Making the changes to the grammar in its body now.** None is
  ratified, and the shared Verb table's test holds the table to the
  grammar's text.
