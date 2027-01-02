---
status: wip
---

# bdw on the shared Verb grammar: proposal

This document captures state as of 2027-01-02. For current state, see
[index.md](index.md).

Only the frame is built (order 2 of [the breakdown](#the-breakdown);
[design.md](design.md) describes it). The maintainer has not ratified this
proposal: what needs a ruling is under
[Decisions for the maintainer](#decisions-for-the-maintainer).
While its status is `wip` this proposal is revised in place, and its
history is in git.

`bdw` stops passing bd's commands through and offers only Verbs of its own
([ADR 0030](../../adr/0030-bdw-offers-only-its-own-verbs.md), bdw offers
only its own Verbs). The contract it builds to is the
[Verb grammar proposal](../verb-grammar/proposal.md): that document fixes
every Verb's name, usage line, arguments, help form, and exit codes, and
this one says only what the grammar leaves to the Wrapper. That is which
bd commands each Verb runs, what each Verb guarantees and refuses on
Beads, what bd can do that no Verb reaches, and the order the work is done
in. Where this proposal needs the grammar changed, the change is
proposed in the grammar proposal, in its section for changes not yet
ratified, and listed under
[Changes to the grammar](#changes-to-the-grammar).
Capitalized terms are defined in [`LEXICON.md`](../../../LEXICON.md).

What this rests on: bd's help pages for every command a Verb runs, and
read-only queries of this repo's Beads database (384 Issues on
2027-01-01, bd 1.3.0), both recorded in the
[bd survey](2027-01-01-bd-survey.md). Nothing was written to a tracker
to test it. What only a write would show is listed under
[Not yet tested](#not-yet-tested), with what the design does until each
is known.

## What stays and what goes

Kept as it is today ([index.md](index.md) describes each):

- The Actor ID derived on every call from the session's environment, and
  passed to bd in its environment.
- The refusal to run without the workspace's Beads config, and the check
  of bd's version against the versions bdw is verified on.
- The background push to the Dolt remote after a write, with its
  allowlist and its failure warning.
- The Exit-code contract, and the line that names the skill to load on
  every refusal and every help page.

Gone when the work is finished:

- The pass-through. A first word that is not `help`, `orient`, `issue`, or
  `tracker` is a usage error, exit 2.
- The tables of bd's read commands and read flags. Whether a call is a
  read comes from its Verb's row in the shared Verb table, and so does
  whether it pushes.
- The refusals of `--actor` and the database-switching flags. No
  argument reaches bd that bdw did not build itself, so a flag no usage
  line defines is refused like any other, exit 2. A caller-set
  `BEADS_DIR` still moves bd to another database, and with it the
  `TRACKER.md` bdw reads (`agent-tooling-24u`, a Known gap today).
- bd's own stderr reaching the caller line by line. bdw reads bd's output
  and prints its own. bd's hints, which name raw `bd` commands, and its
  housekeeping lines are not shown. When bd fails, its reason is printed
  after `bdw:`.

## Shape of the code

`cli/bdw` stays one executable. It finds the Verb by walking the shared
Verb table, parses the arguments with the shared parser (both on `main`
since `agent-tooling-u9n.29`, the shared Verb table, its test, the token
function, and the argument parser; [their design](../verb-grammar/design.md)
says what a Wrapper registers), and calls the Verb's function in a
new package, `cli/lib/beads/`. That package holds:

- the one place bd is run: the Actor's environment, the two probes, JSON
  in, and bd's failures translated into the Exit-code contract;
- the Tracker Schema as bdw uses it: loaded, warnings printed, tokens
  resolved to kinds, priorities, states, Close Reasons, and labels;
- the Stand-in Labels: their names, and the one function that works out
  which labels a write adds and removes;
- the check on whose Issue it is;
- one module per Verb Group for the Verbs themselves, and bdw's help text
  for each.

A default Verb and its `issue any` twin are one function, called with the
check on or off.

**Exit codes** follow the
[Exit-code contract](../../index.md#exit-code-contract):

- A bd that fails exits 1, with bd's reason.
- An Issue ID that names nothing exits 3. This settles
  `agent-tooling-cjvo.8` (a missing Issue exits 3 and not 1).
- The grammar's refusals, and a refusal that names state the caller must
  change first, exit 2.
- A Verb asked for what already holds changes nothing and exits 0, and
  says so. It answers that before it checks whose Issue it is.
- A Verb that makes more than one write and stops after some of them
  exits 5. Its JSON lists the steps that landed and says that the same
  call finishes it. This is the contract's second case for 5, as
  `fjw-pr-close` has it today.

**Output.** A read prints one JSON document. A write prints a JSON plan
with `"action": "applied"`, the Issue ID, and the steps it took.

## Which TRACKER.md bdw reads

bdw reads the `TRACKER.md` beside the database: the file in the directory
that holds the `.beads/` bd resolves to. From a harness worktree bd
resolves to the primary checkout's `.beads/`, so every worktree of a repo
reads the primary checkout's `TRACKER.md`, whatever branch the worktree
is on. `orient` prints the path it read.

The database is shared by every session, so what is enforced on it should
not depend on the branch a session stands on. The ruling that covers this
([use-issues design](../use-issues/design.md#how-a-wrapper-uses-the-schema))
says bdw reads "the `TRACKER.md` of the workspace it stands in, which is
the repo whose `.beads/` it already uses". In a worktree those are two
files, and this takes the second.

What it costs, stated plainly:

- It is the primary checkout's working file, not a reviewed copy. If the
  primary checkout is on another branch, or holds an edit that is not
  committed, that is what bdw enforces. ghw and fjw read the default
  branch from the forge, so no local file is an input to any of their
  Verbs; bdw cannot say the same.
- The primary checkout is the human's, and agents do not write to it, so
  an agent cannot change what is enforced by editing its own worktree.
- A session whose branch changes `TRACKER.md` sees bdw enforce the old
  file until the branch merges and the primary checkout is brought up to
  date.

When the file is missing, unreadable, or has problems, bdw follows the
rule in that section: it works with what is valid, prints every problem as
a warning, and refuses only a destructive write (`tracker prune`) that
rests on a section that is not complete.

## Stand-in Labels on Beads

Beads has fields for an Issue's kind and priority. It has none that can
hold an open Issue State or a Close Reason, and none for waiting on a
person, so those three are Stand-in Labels
([ADR 0033](../../adr/0033-a-wrapper-set-label-records-what-a-tracker-has-no-field-for.md),
a Wrapper-set label records what a tracker has no field for).

| Records | Label | Example |
|---|---|---|
| An open Issue State | `state:<token>` | `state:needs-triage` |
| A Close Reason | `close-reason:<token>` | `close-reason:done` |
| Waiting on a person | `human` | `human` |

`<token>` is the token of the Tracker Schema's name, from the shared token
function. The form is Beads' own: bd calls `<dimension>:<value>` a state
label, and its `set-state` and `state` commands write and read that form.
bdw does not use `set-state`, which files an event Issue for every change.

**The separator is a colon,** for three reasons. It is bd's own form, so
bd's `state` command and its label filters read what bdw writes. This
repo's Area Labels already use it (`area:wrappers`), so every label with
two parts reads one way. And Beads has nothing the other choice would
buy: a slash earns its place on Forgejo, where a label with a slash
sits in an exclusive scope and the server itself keeps an Issue to one
value, and Beads has no exclusive labels, so bdw does that arithmetic
itself whatever the separator. ghw's scoping proposes the colon too. If
one separator is ruled for every Wrapper and it is the slash, bdw can
follow it: the cost is that bd's own `state` command no longer reads
the labels, which no Verb depends on.

- **One value at a time.** Every Verb that names a state or a Close Reason
  first reads the Issue, then removes every `state:` and `close-reason:`
  label it carries and adds the one it was given, in one `bd update`. So
  an Issue that somehow holds two is corrected by the next such Verb.
- **What a Verb leaves.** An open Issue carries one state label and no
  Close Reason label. An Issue a Verb closes carries one Close Reason
  label, no state label, and no `human`. Issues closed before the rebuild
  carry what they carry ([Existing data](#existing-data)).
- **The label Verbs refuse all three forms**, declared or not, and point
  to the Verb that sets each.
- **A Tracker Schema that declares a `state:` or `close-reason:` label**
  has a problem, which bdw prints as a warning on every call that reads
  the schema. The Stand-in meaning holds. A schema that declares `human`
  has none: this repo's does, and the label means the same thing there.
- **A label a child would inherit.** bd copies a parent's labels to a new
  child. bdw files every Issue with that turned off
  (`--no-inherit-labels`), so a child takes only the labels the call
  names. A filer therefore names the Area Label on every filing, which
  the grammar already requires. `issue parent set` compares the child's
  labels before and after the move and takes off any the move added.
- **Filtering.** `issue list --state=` and `--close-reason=` match the
  label. bdw reads the open Issues from bd and filters them itself, since
  bd's own ready query knows neither the state label nor the waiting
  mark.
- **An Issue with no state label, or with two,** has an Issue State of
  `null` in every read, and `issue list --state=` never matches it. Until
  the pass that labels the existing Issues has run
  (`agent-tooling-84n3.2`, every open Issue carries its Issue State
  label), that is every open Issue.

### A Verb's writes, and what a stop between them leaves

A Verb runs its writes in the order below. Each order is chosen so that
the same call run again finishes the work and repeats nothing.

| Verb | Writes, in order | Left by a stop part way | Run again |
|---|---|---|---|
| `issue create` | one `bd create`, carrying the state label, the labels, the parent, the blockers, and where the Issue was discovered from | nothing, or the whole Issue | see below |
| `issue claim` | the claim and the state label in one `bd update`; if bd will not take both at once, the claim, then the label | claimed, with the old state label | the claim repeats harmlessly, the label lands |
| `issue release` | the note, as a comment; the state label; the release | still claimed, with the note written | the note is found and not written twice |
| `issue move` | the note; the state label | the note without the move | as release |
| `issue human-input request` | the `human` label and the state label in one `bd update`; the note; the release, if the caller holds the claim | marked and still claimed | as release |
| `issue close` | the Close Reason label in, and the state label and `human` out, in one `bd update`; `bd close` with the reason file | see below | the close lands |
| `issue close` on an Issue already closed with no Close Reason label | the reason, as a comment; the Close Reason label in, and any state label or `human` out | the reason written and no label | the comment is found and not written twice, and the label lands |
| `issue reopen` | the reason, as a comment; `bd reopen`; the state label in and the Close Reason label out | closed with the reason written, or open and still carrying its Close Reason label | the rest lands |
| `issue duplicate`, `issue supersede` | the reason, as a comment; the labels, as for a close; `bd duplicate` or `bd supersede`, which links and closes | open, labelled as closed | the link and the close land |
| `issue merge` | the survivor's description; then each other Issue, as `issue duplicate` | some of the others still open | the rest are closed |
| `issue parent create` | `bd create` for the parent; each named Issue moved under it | a parent with some or none of its children | the parent is found and not filed twice |

`issue human-input request` sets the state with the mark, where the
grammar's list of steps sets it last; the steps are the same.
`bd duplicate` and `bd supersede` make the grammar's two steps, the link
and the close, in one.

What the orders alone do not give:

- **A closing Verb checks before it writes.** bd is said to refuse a
  close while the Issue has an open child, or an open Issue or an open
  gate blocks it (its help says so in one place and not in another, and
  it is untested). So before any write, `issue close`,
  `issue duplicate`, `issue supersede`, and `issue merge` look for those
  in the read they have already made, and refuse with nothing written,
  exit 2, naming what is in the way. `issue merge` checks every Issue it
  will close before it rewrites the survivor. If bd's close fails after
  the labels are written, for a refusal the check missed or for any other
  reason, bdw puts the labels back. Where that lands and nothing else the
  call wrote remains, nothing has changed, and the Verb exits 1 with bd's
  reason. Where something remains (the labels, a reason comment, a
  survivor already rewritten, an Issue already closed), the Verb exits 5
  and says what is left. If the tests show bd refuses none
  of these, the check goes: the grammar does not ask for it.
- **Work already done is skipped before the check on whose Issue it is.**
  A claimant that is not the filer stops being the owner of an Issue once
  it is closed. So a second run of `issue close`, `issue duplicate`,
  `issue supersede`, or `issue merge` first looks at whether each Issue is already closed as
  asked, reports it as done, and checks only the Issues it still has to
  change.
- **A note is not written twice.** Before it writes a note, bdw reads the
  Issue's latest comments and skips the write when the caller's own last
  comment is the same text.
- **A parent is not filed twice.** Before `issue parent create` files, it
  looks for an open Issue the caller filed with the same title and kind.
  If one exists it is taken as the parent from the earlier run, and the
  output says it was found and not filed. Under the fallback Actor ID,
  which `issue any parent create` runs under, "the caller filed" cannot
  be told, so the look-up is skipped and the output says a second run
  files a second parent.
- **`issue create` cannot always tell whether it landed.** When bd is
  interrupted, or answers with nothing bdw can read as the new Issue's
  ID, the Verb exits 1 and says that the write may have landed and that
  the caller looks for the Issue before filing again.
- **`issue release` run again** finds the Issue unclaimed. Where the
  state is the one named and the caller's last comment is the note, the
  work is done, exit 0. On any other Issue nobody holds, it exits 2 and
  points to `issue move`, and on one another Actor holds it names the
  holder and `issue any release`.

## The Verbs on Beads

Each row is what bdw runs. Every write is preceded by one read of the
Issue (`bd show`), which the checks and the label arithmetic need.

| Verb | On Beads |
|---|---|
| `orient` | The Tracker Schema with each value's token and every problem found in it; the path of the `TRACKER.md` read; the kinds, statuses, and labels bd holds; the three link types; the caller's Actor ID and whether it is the fallback; bd's version and whether bdw is verified on it; whether a push is owed or failing |
| `issue show` | `bd show` with short links, comments, and dependents asked for. Several Issues are one call |
| `issue list` | One `bd list` of every open Issue, gates included, plus the closed ones when `--closed=` asks. Every filter, the order, and `--limit=` are applied by bdw, so a cut is always reported. Then one `bd show` naming the listed Issues whose row needs a comment: the ones that carry `human`, and closed ones whose reason bd's close reason does not hold |
| `issue search` | `bd query` over titles and descriptions, open and closed. bdw ranks the hits and picks out the matching lines |
| `issue create` | `bd create` with the title from the file's first line, the description from the rest, and the labels, parent, blockers, and `--discovered-from=` link in the one call. Refuses a kind, priority, state, or label the Tracker Schema does not declare, a filing that lacks a label on an axis every Issue carries, and an empty description |
| `issue comment add` | `bd comments add` |
| `issue claim` | `bd update --claim`. See [The claim](#the-claim) |
| `issue release` | `bd unclaim --if-assignee=<caller>`, which releases only the caller's own claim |
| `issue any release` | `bd unclaim --force` |
| `issue edit title` | `bd update --title`, with the title read from the file. bd has no file form, and needs none: bdw passes the text to bd directly, so no shell or Permission rule reads it |
| `issue edit body` | `bd update --body-file`. Refuses an empty file |
| `issue edit kind`, `priority` | `bd update --type`, `--priority`. A kind's token is its bd type name. Priorities map to bd's five levels by position, the first declared being level 0 |
| `issue label add`, `remove` | `bd label add`, `bd label remove`. A declared label is stored under its name |
| `issue link add`, `remove` | `bd dep add --type=`, `bd dep remove`. See [Links](#links) |
| `issue parent set`, `clear` | `bd update --parent=<id>`, `--parent=""` |
| `issue parent create` | As in the table above. Takes the flags `issue create` takes |
| `issue move` | The note and the label only. Beads' status does not change |
| `issue close` | As in the table above. Refuses `duplicate` and `superseded` where the schema declares them. On an Issue already closed with no Close Reason label it writes the reason as a comment, since bd sets its close reason only when it closes, then adds the label and takes off a state label or `human` left on it. Where a Close Reason label is there, it changes nothing |
| `issue reopen` | As in the table above. Its output says when the Issue still carries `human` from before it was closed |
| `issue duplicate`, `supersede` | bd's own commands, which link and close. The reason goes in a comment, since neither command takes one and both leave bd's close reason empty |
| `issue merge` | As in the table above. The reason bdw writes on each closed Issue names the survivor. It moves nothing else, and its output lists the children and links left with each closed Issue |
| `issue human-input request`, `clear` | The `human` label. No gate |
| `issue delete` | `bd delete --force` |
| `tracker plan`, `apply`, `prune` | See [The tracker Verbs](#the-tracker-verbs) |

**Comments a Verb writes.** A release note, a move note, a reopen reason,
a duplicate or supersede reason, a Close Reason recorded on an Issue
that was already closed, and a request for a person's input are each a
Beads comment whose first line names the Verb and its value
(`bdw: issue release in-review`), followed by a blank line and the file's
text. `issue comment add` writes its file's text as it is. One function
builds that line and reads it back, so every Verb
writes the form that the reads look for. `issue show` reads from the
latest such comment who an Issue waits on and why, and the reason of a
close that bd's own close reason does not hold.

**Omitted.** `issue comment edit`, `issue comment delete`, and their two
twins. Each exits 2 with the reason the shared Verb table holds for
bdw, that Beads' comments are add-only. `help` lists the four in a
section of their own with that reason, and adds what to do instead: add
a comment that corrects the earlier one.

**What help says beyond the shared usage line.** Each Verb's page states
the bd commands it runs, in order; what it refuses; and, for a Verb with
more than one write, what a stop part way leaves. The platform facts an
agent would otherwise learn by surprise are stated where they apply: a
claim by the same Actor ID succeeds again; `issue delete` deletes at once
and rewrites the mentions of the Issue in the Issues linked to it; one
Issue holds one link to another Issue; what stops a close; and, on
`issue show`, that the log of an Issue filed before the rebuild is partly
in `beads.notes`.

## Whose Issue it is

The grammar's check reads two fields. An Issue is the caller's when Beads'
status is `in_progress` and its assignee is the caller's Actor ID, or when
its `created_by` is the caller's Actor ID and no other Actor holds a
claim on it. A closed Issue keeps its old assignee, so the assignee alone
never counts as a claim.

- **The fallback Actor ID** that sessions share is `attended-<user>`, or
  `attended-unknown`: what bdw derives when the environment gives it
  neither a session ID nor a job. Under it the checking Verbs and
  `issue claim` refuse, exit 2, and say that the harness provides the
  session's identity and that the agent reports the fault to whoever runs
  the session. An ID derived from the job alone (`claude-job-<job id>`)
  is not shared between sessions and counts as an identity.
- **Filer Actor IDs in older shapes, or missing.** 162 Issues were filed
  under an ID derived from the job and not the session, and 13 imported
  Issues have none. "Filed by the caller" is an exact match with the
  caller's present Actor ID, which holds only within the session that
  filed, so these never match and need no migration.

### The claim

- **bd's claim is atomic** when nobody holds the Issue. bdw adds one check
  before it: when the Issue is already `in_progress` under another Actor
  ID, `issue claim` refuses, exit 2, and names the holder.
- **A repeat claim by the same Actor ID succeeds**, so two agents that
  share an Actor ID (a session and its sub-agents) cannot be told apart.
  bdw's output says whether the claim was new or already held, and the
  skills keep the rule that an agent sharing its session's Actor ID does
  not claim.
- **The lease is ignored.** bd gives a claim a five-minute lease that only
  `bd heartbeat` extends. In bd 1.3.0 a lapsed lease changes nothing that
  was observed: Issues stay claimed for weeks after it. bdw offers no Verb
  that renews a lease and reads a claim only from the status and the
  assignee, so a claim holds until it is released. Because bdw checks the
  holder itself, that stays true even if bd lets another Actor claim once
  a lease has lapsed, which is untested. This settles
  `agent-tooling-3lo` (decide the lease procedure): there is none.
- **A newer bd may not agree.** bd 1.4.1 and later are reported, and not
  verified here, to count a claim as live only while its lease is. Before
  a bd past 1.3 joins the verified versions, the scratch-database tests
  say what a claim with a lapsed lease is there.
- **Taking over a claim is two calls**, `issue any release` and then
  `issue claim`. bd has an atomic transfer and the grammar has no Verb for
  it. The gap is harmless: if another Actor claims in between, the second
  call is refused and names them.

## Reads

**Ready work** is worked out by bdw from one read of the open Issues. An
Issue is ready work when its Beads status is `open`, it does not carry
`human`, and it has neither a blocker nor a child that is not closed. A
blocker or a child in any status but `closed` counts, a claimed one
included, and so does an open gate left from before the rebuild. An Issue
in one of bd's other statuses (`blocked`, `deferred`, `pinned`, `hooked`)
is not ready work; this repo uses none of them, and `tracker plan`
reports any. bd's own ready query is not used: it lists a Branch Issue
beside its open children, and it lists an Issue that waits on a person.

**What `issue show` and a row of `issue list` hold** is the grammar's
list. On Beads the claim is the assignee and `started_at` of an Issue
whose status is `in_progress`; a link of a type outside bdw's three is
shown under bd's own name for it; and times are bd's exact instants. A
row's children and the Issues it blocks are worked out from the other
rows, so a list of open Issues names an Issue's open children only;
`issue show` names them all.

**Fields only Beads has.** bd holds five things that no Verb writes:
notes, a design field, acceptance criteria, metadata, and an external
reference. `issue show` returns them, read-only, under one `beads` key, so
that what is already recorded stays readable once raw bd is gone: 148
Issues have notes, 91 have metadata (a branch and a pull request, mostly),
13 have an external reference, and 1 has a design. A row of `issue list`
leaves the key out, as it leaves out the description.

**`issue search`** takes up to 10 query lines and returns up to 50 hits,
and refuses a file with more lines, exit 2. A line is plain words; one
that holds a quote or a backslash is refused, since bdw quotes each word
for bd's query language itself. A hit in a title ranks above a hit in a
description, then an Issue that more lines matched, then an open Issue
above a closed one.

## Notes and comments

Beads has two logs. `issue comment add` writes a Beads comment, and so
does every Verb that leaves a note. A comment has what the grammar asks
of one: an ID, an author, and a time. A note has none of them: notes are
one text field that each append makes longer.

The notes that exist stay where they are, shown by `issue show` under the
`beads` key. Nothing writes to the notes field again. An Issue filed
before the rebuild therefore has its log in two places, notes up to the
changeover and comments after it. That matters on this repo: rulings the
maintainer made are in notes, and so is the whole friction log
(`agent-tooling-w7p.4`). An agent that reads an Issue reads the `beads`
key with it, and help for `issue show` says so.

## bd operations with no Verb

Each bd operation in use today, sorted as ADR 0030 asks. None needs a new
Verb in the grammar; one needs a flag.

| In use today | Becomes | Why |
|---|---|---|
| `ready`, `list`, `show`, `search`, `children`, `blocked`, `count`, `stale`, `status` | `issue list`, `issue show`, `issue search` | a row of `issue list` holds what each of these was read for |
| `epic status --eligible-only` | `issue list --ready=yes --kind=epic` | not the same list, and the better one: it also gives an epic with no children yet, which is due its first pass, and leaves out one that is claimed, blocked, or waiting on a person |
| `human list` | `issue list --human-input=yes` | |
| `types`, `statuses`, `label list-all`, `where`, `info`, `version` | `orient` | |
| `find-duplicates` | `issue search` | the search is run before filing, as create-issue asks |
| `note`, `comments add` | `issue comment add` | |
| `update --claim`, `unclaim` | `issue claim`, `issue release` | |
| `update` with a field, `label`, `dep`, `duplicate`, `supersede`, `close`, `reopen`, `create` | the Verb for each | |
| `--deps=discovered-from:<id>` at filing | `issue create --discovered-from=<issue>`, a flag proposed in the grammar | 149 Issues carry the link. As a second call it would be refused under the fallback Actor ID, where filing still works, and the provenance would be lost |
| A pull-request gate, and `gate check` | dropped | see below |
| A human gate | dropped | ruled with the grammar: the waiting mark is the `human` label, and ready work leaves a marked Issue out |
| `--set-metadata` for a branch, a pull request, a document | dropped | the description's pick-up note says where the work stands, branch and pull request included, and a commit names its Issue in a trailer. What is recorded stays readable under `beads` |
| The design field | dropped | one Issue uses it. Design belongs in the project's documents, and the Issue points to them |
| `heartbeat`, `reclaim` | dropped | see [The claim](#the-claim) |
| `prime` | dropped | `.beads/PRIME.md` is a file, and an agent reads it. bd's own text, which `prime` prints when the file is missing, teaches raw bd |
| `defer`, `undefer`, `set-state`, `update --status`, `tag`, `priority`, `q`, `todo`, `label propagate`, `recompute-blocked` | dropped | allowed today and taught by no skill. The lowest Issue Priority already means "not planned, kept so it is not lost" |
| `history`, `diff`, `graph`, `dep tree`, `lint`, `doctor`, `query` | dropped | no skill uses them |
| The setup calls: `init`, `config set`, `dolt remote`, `backup`, `metrics off` | a person's | setup is outside the core workflow. `tracker apply` covers the one setup step that follows from the Tracker Schema, telling Beads of a kind |
| bd's own help | bdw's `help` | |

A dropped operation is a person's to run, with raw `bd`, until it earns a
Verb in the grammar.

**What a pull-request gate did, and what does it now.** A gate kept an
Issue out of ready work until its pull request merged, `gate check` found
the merge, and the gate held the pull request's number. After the
rebuild:

- An Issue whose work waits on a merge is released into the review state.
  An agent's queue is ready work in the states it works, so a builder's
  queue leaves it out.
- The release note names the pull request, and the pull request names the
  Issue in its trailer.
- Nothing finds the merge by itself. `issue list --state=in-review` is the
  list of what waits, and whoever merges the pull request closes the
  Issue: on this repo that is the tech lead session. An Issue left in
  review after its merge is a triage pass's to find.
- What is lost is the automatic step and the block on closing. The block
  on closing served nothing.

## Force flags and gates

The grammar has no force flag, so bdw decides each of bd's inside the
Verb, and help says which way.

- **`issue delete` passes bd's `--force`.** Without it bd only previews,
  and a Verb named delete that deletes nothing would do less than its
  name says. The delete is permanent, orphans the Issue's dependents, and
  rewrites the mentions of the Issue in the Issues linked to it. It never
  passes `--cascade`.
- **`issue close` never passes `--force`.** What bd refuses, bdw refuses
  first and with nothing written
  (see [A Verb's writes](#a-verbs-writes-and-what-a-stop-between-them-leaves)).
  No Verb opens a gate, so only a gate left from before the rebuild, or
  one opened through the pass-through while it remains, can stop a close.
  Resolving it is a person's.
- **`issue any release` passes `--force`** to bd's release, which is how
  bd releases another Actor's claim.

**The gates that exist.** None is open: the 99 gates in the database (87
for a pull request, 12 for a person) are all closed, so nothing needs
converting. The one open Issue that carries `human` keeps it, and the
rebuilt ready work leaves it out. The use-bd text that teaches gates goes
when the skills move to the Verbs.

## Links

bdw's link types are `blocked-by`, `relates-to`, and `discovered-from`.

- **`issue link add`** always passes the type to bd, which otherwise makes
  a blocking link. `blocked-by` is bd's `blocks`, with the first Issue the
  one that waits.
- **The closed set is the refusal.** bd's other types, `parent-child`,
  `duplicates`, and `supersedes` among them, are not values of
  `<link-type>`. Naming one exits 2 and names the Verb that makes that
  link: `issue parent set`, `issue duplicate`, `issue supersede`.
- **An Issue holds one link to another Issue.** A link runs from one
  Issue to another: from the Issue that waits to its blocker, from a
  child to its parent, from a duplicate to its canonical Issue. bd
  refused a second link from an Issue to the same other Issue when this
  repo tried it (entry 52 of the friction log, `agent-tooling-w7p.4`).
  A link that runs the other way is not in the way: this repo's data
  holds three pairs of Issues linked in both directions. The
  scratch-database tests pin both. So:
  - `issue link add` of the link that is already there changes nothing,
    exit 0;
  - `issue link add` where the first Issue already holds a link of
    another type to the second exits 2 and names that link.
- **`issue link remove`** reads the link from the first Issue to the
  second and removes it only when its type is the one named, since bd's
  removal takes no type. Where there is no such link, it changes
  nothing, exit 0. Where the link is of another type, it exits 2 and
  names it. If the tests show that an Issue can hold two links to one
  other Issue after all, `issue link remove` refuses that case, since bd
  could not be told which one to take.
- **The Verbs that make bd's other links meet the same rule.**
  `issue duplicate`, `issue supersede`, and `issue merge` link the Issue
  to another, and `issue parent set` and `issue parent create` make bd's
  parent link. Where the Issue already holds a link of another type to
  that same Issue (a duplicate is often already `relates-to` its
  canonical Issue), bd is expected to refuse the second. So each of
  these Verbs looks for such a link before any write and refuses,
  exit 2, with nothing written, naming the link and
  `issue link remove`: taking a link off is more than the Verb's words
  promise. `issue create` refuses two of `--parent=`, `--blocked-by=`,
  and `--discovered-from=` that name one Issue. If the tests show that an
  Issue takes both links, these checks go.
- **`relates-to` reads the same both ways,** so for it a link in either
  direction is the link: `issue link add` finds it there, exit 0, and
  `issue link remove` takes it. Whether bd stores it one way is for the
  tests to say.
- **Links of other types that exist.** The database holds 10 links of
  bd's type `related`, which is not `relates-to`. `issue show` prints them
  under bd's name, no Verb removes them, and `tracker plan` counts them.

## The tracker Verbs

Beads has no list of labels apart from the ones Issues carry, its
priorities are five fixed levels, and the only structure it must be told
of is a custom Issue Kind.

- **`tracker plan`** reports, and changes nothing:
  - kinds the Tracker Schema declares that bd does not know, and kinds bd
    accepts that the schema does not declare;
  - priorities beyond the five levels bd has, and levels no declared
    priority maps to that Issues are in;
  - labels in use that the schema does not declare, with the Issues that
    carry each;
  - Issues that lack a label on an axis every Issue carries;
  - open Issues with no state label, or more than one; closed Issues with
    no Close Reason label, or still carrying a state label or `human`;
    open Issues that carry a Close Reason label; and Stand-in Labels that
    derive from nothing the schema declares now;
  - Issues in a Beads status other than `open`, `in_progress`, and
    `closed`, links of a type outside bdw's three, and open gates.

  Each list of Issues is cut at a stated length and says how many it left
  out. ghw's scoping proposes a flag for this Verb,
  `--schema-ref=<branch>`, that reads the Tracker Schema from a branch
  so that an owner sees what a change would do before merging it
  (`agent-tooling-u9n.36`, the grammar takes ghw's proposed changes,
  once ratified). If it is ratified, bdw honours it: it reads that
  branch's committed `TRACKER.md` through version control, in the
  checkout that holds the database. That is the one place bdw would
  read version control, and it answers the scenario under decision 4.
  This is the check that `agent-tooling-u9n.23` (check that a repo's
  Beads holds what its Tracker Schema declares) asks for, and that Issue
  builds it.
- **`tracker apply`** tells bd of each declared kind it does not know
  (`bd config set types.custom`). It adds no label: on Beads a label
  exists once an Issue carries it, and a Stand-in Label is created by the
  first Verb that sets it. On this repo it has nothing to do, since all
  six declared kinds are bd's own.
- **`tracker prune`** strips each undeclared label from every Issue that
  carries it, and removes a custom kind the schema no longer declares
  when no Issue has it. It refuses a kind that Issues still have and
  names them; `issue any edit kind` moves them first. It never strips a
  Stand-in Label, and it is refused unless the schema's label and kind
  sections are complete.

## Existing data

| In the database today | What becomes of it |
|---|---|
| 146 open Issues with no state label | Labelled by a triage pass through `issue any move` (`agent-tooling-84n3.2`, every open Issue carries its Issue State label). Until then their Issue State reads as `null` |
| 139 closed Issues, gates aside, with no Close Reason label | Left as they are. `issue list --close-reason=` does not list them, and `tracker plan` counts them. `issue close` on one records its Close Reason, so a triage pass can fill them in if that is ever wanted; nothing in the rebuild depends on it |
| 5 undeclared labels on 14 Issues | `agent-tooling-aio.7` (convert the imported type labels to Beads types) retires them, as planned before the rebuild. `tracker plan` lists them until then |
| 27 open Issues with no Area Label | Reported by `tracker plan`; a triage pass adds them |
| `human` on 48 Issues, 47 of them closed | The open one keeps it. The closed ones keep it too: nothing reads it on a closed Issue, `tracker plan` counts them, and `issue reopen` on one says the mark is there |
| 10 links of type `related` | See [Links](#links) |
| Filer Actor IDs in two shapes, or missing | See [Whose Issue it is](#whose-issue-it-is) |
| Notes on 148 Issues, metadata on 91 | See [Reads](#reads) |

## Not yet tested

Each of these needs a write to find out, and no write was made for this
proposal. The Issue asked that each be tested before the proposal relies
on it; instead the first Issue of the breakdown
(`agent-tooling-84n3.3`, bd's behaviour that the Verbs rely on is pinned by tests against a
scratch database) tests them, before any Verb that writes is built, and
corrects this document where an answer changes it. The
[bd survey](2027-01-01-bd-survey.md#what-only-a-write-would-show) lists
all of them; these are the ones the design turns on, with what it does
until each is known.

| Unknown | Until it is known |
|---|---|
| Whether one `bd update` takes a claim and a label change together, and lands them together | the two-call order is stated and safe to run again |
| Whether another Actor can claim once a lease has lapsed | bdw checks the holder before it claims |
| Whether bd refuses to close on an open child or an open blocker, and whether `bd duplicate` and `bd supersede` refuse the same way | bdw checks for both before it writes, and puts the labels back if bd refuses anyway |
| Whether a closed Issue takes a label and a comment | every Verb that closes sets the label first. Recording a Close Reason on an Issue that is already closed, and the reason comment of a reopen, need it; each reports bd's refusal if it comes |
| What a reopen does to bd's close reason, to the assignee, and to a duplicate or supersede link; and whether an assignee left on an open Issue stops another Actor's claim | `issue show` prints what bd holds. If a left-over assignee gets in the way, `issue reopen` clears it |
| Whether an Issue can hold two links to one other Issue, for bdw's three types and for bd's parent, duplicate, and supersede links, and that a link running the other way is not in the way | see [Links](#links): every Verb that makes a link looks first |
| Whether bd refuses a child under an Issue that is not an epic | bdw adds no check of its own (the maintainer ruled on 2026-11-24 that no kind is designated). If bd refuses, the refusal names `issue edit kind` |
| Whether `--no-inherit-labels` stops every inherited label, and whether moving an Issue under a parent copies labels | the label arithmetic removes any `state:` or `close-reason:` label the Verb did not set, and `issue parent set` takes off what the move added |
| Whether a repeated `bd duplicate`, `bd supersede`, `bd close`, or label write is a no-op or an error | bdw reads the Issue before each step and skips a step that has landed |
| What `bd unclaim` does to an Issue nobody holds, and what `bd delete --force` does to children | help for `issue release` and `issue delete` states what the tests find |
| What a label may contain, and how bd's query language quotes | the Stand-in forms use characters labels already carry; `issue search` refuses quotes and backslashes |
| What `bd create` prints, and whether a blocker given at filing holds from the first moment | the tests pin the output bdw parses |
| Whether a write that loses bd's lock can report success and do nothing, as reported upstream on an older version | out of this proposal's reach; `agent-tooling-5ut6` (measure the background push against bd's lock under load) owns it |

The tests run real `bd` against a database they create in a temporary
directory, never the workspace's. They are the check ADR 0030 asks for
when bd is upgraded, and they are how a newer bd joins the versions bdw
is verified on. Whether an agent may run them is a decision below.

## Changes to the grammar

Seven, each proposed in the [Verb grammar proposal](../verb-grammar/proposal.md),
under "Proposed changes, not yet ratified". None is made in the
grammar's body or in the shared Verb table, which its test holds to that
body. Once the maintainer has ruled, `agent-tooling-u9n.37` (the grammar and the shared
Verb table take the changes bdw's scoping proposed) folds the ratified
ones in, on `main`. The first three describe bdw. The last four bind ghw
and fjw as well.

The Issues of the breakdown are written to the proposed answer to each.
One of them cannot be built ahead of its ruling: the shared parser
refuses a flag the table does not hold, so `issue create` waits on `agent-tooling-u9n.37`
for `--discovered-from=`.

1. **A read may carry fields only its platform has.** Added to "How a
   Wrapper may differ": a Wrapper may return, under one key named for its
   platform, what its platform holds and no Verb writes. This is a new
   kind of departure: the platform does not make the shared form
   impossible. The other way to keep 148 Issues' notes readable is to
   move every note into a comment.
2. **The bdw cells of "What differs by platform"** would say what this
   proposal settles: the claim's lease is neither read nor renewed;
   `issue comment add` has a row, and writes a Beads comment;
   `issue close` on an Issue that is already closed puts the reason in a
   comment; a row of `issue list` names an Issue's children only among
   the Issues listed; and the Stand-in Labels on Beads are named
   `state:<token>` and `close-reason:<token>`.
3. **The sentence that left label inheritance "to confirm when bdw is
   scoped"** would state the rule: an Issue is filed with Beads' label
   inheritance turned off.
4. **A Verb that closes an Issue removes the mark that it waits on a
   person.** Otherwise an Issue closed while marked, and later reopened,
   leaves ready work without anyone having asked.
5. **Two exit-code rules, stated for every Wrapper.** A Verb that stops
   after some of its writes exits 5, as the Exit-code contract already
   has it. A Verb asked for what already holds (a link that is there, a
   link to remove that is not, a close already recorded) changes nothing,
   exits 0, and answers before it checks whose Issue it is.
6. **`issue create --discovered-from=<issue>`,** a new flag. It records
   the Issue whose work surfaced the new one, in the platform's own link
   where it has one; a Wrapper whose platform has none refuses the flag.
   The use-issues requirements ask that the filing Verb record it.
7. **Three silences filled.** `issue create` and `issue edit body` refuse
   an empty description. `issue merge` moves nothing but what it says:
   the children and links of an Issue it closes stay with that Issue, and
   the output lists them. An Issue whose state is recorded nowhere, or
   twice, reads as having none, and no `--state=` matches it.

## The three use-bd Issues this overlaps

Each was blocked on this proposal. The rulings below are proposed, and
each Issue carries its own as a note.

| Issue | Proposed ruling | What survives, and where |
|---|---|---|
| `agent-tooling-aio.4` (bdw's own ready, and the Branch Issue pass rules) | Close as superseded | Ready work is `issue list --ready=yes` (`agent-tooling-84n3.6`, bdw issue list and search). The claim refusal was overruled on 2026-11-13. Releasing a claim when children are added is ruled out by the grammar: a Verb does no more than its words promise. Whether bd refuses a child under a non-epic is tested in `agent-tooling-84n3.3` (the scratch-database tests), and the use-bd sentence about epics is reworded in `agent-tooling-84n3.17` (the skills teach the Verbs) |
| `agent-tooling-aio.5` (one filing Verb, `bdw file graph`) | Close as superseded | One Verb for every change to structure is what ADR 0017 (delegation as Permission rules on situation-split Verbs) rules out. Its checks are in `issue create`, the link Verbs, and the parent Verbs. Filing a whole breakdown in one call has a home in `agent-tooling-yi0j` (add a split Verb, with the manifest format it needs). Its near-duplicate search, its lint warnings, and its echo of what left ready work are not carried over |
| `agent-tooling-aio.6` (bdw config file, label checks, text file forms, the Docs Inbox Verb) | Close as superseded | The label scheme is the Tracker Schema, and the label checks and file forms are the grammar's. A bdw config file has nothing left to hold. Document pointers as metadata are dropped (above). Putting material in a Docs Inbox is writing a file and then `issue create`, which needs no Verb; whether this repo has a Docs Inbox is `agent-tooling-vzvl` (decide whether this repo has a Docs Inbox) |

The sections of [use-bd's version-one proposal](../use-bd/v1-proposal.md)
those three implement ("The Issue hierarchy", "Filing is a plan file",
"One Skill, many repos", and the file forms under "How bdw carries
policy") are superseded with them, by the grammar and this proposal. That
document is a record of its date and is not edited. Its "Identity and
claims" section also has a gate behind work that waits on a person, which
the grammar's rulings replaced. The three `planned` rows in
[use-bd's Status](../use-bd/index.md) that link it change when the
rulings are ratified (`agent-tooling-84n3.17`).

Other open Issues the rebuild settles. Each is closed once its answer is
on `main`, by the Issue its row names, and carries a blocking link to
that Issue so that it is not built apart from the rebuild:

| Issue | Settled by | Closed by |
|---|---|---|
| `agent-tooling-cjvo.8` (a missing Issue exits 3) | `agent-tooling-84n3.4` (bdw walks the shared Verb table) | `agent-tooling-84n3.18` (the rebuilt bdw on `main` and installed) |
| `agent-tooling-3lo` (decide the lease procedure) | `agent-tooling-84n3.8` (bdw issue claim, release, and move): there is none | `agent-tooling-84n3.18` |
| `agent-tooling-pyu5` (teach and grant moving, splitting, and merging a child) | `agent-tooling-84n3.11` (bdw issue link and parent) and `agent-tooling-84n3.13` (bdw issue duplicate, supersede, merge, delete). Splitting stays with `agent-tooling-yi0j` (add a split Verb) | `agent-tooling-84n3.18` |
| `agent-tooling-j6x` (a shipped way to expand the canonical rule set) | `agent-tooling-84n3.15` (the canonical rule set): the new set is short enough to ship as literal rows, with nothing to expand | `agent-tooling-84n3.18` |
| `agent-tooling-2e4x` (put reopen in a higher tier than close) | `agent-tooling-84n3.15` asks for `issue reopen`; the old `bdw reopen` row goes with the pass-through | `agent-tooling-84n3.19` (the pass-through retired) |
| `agent-tooling-u9n.24` (whether the canonical rules keep granting `set-state` and `update --status`) | `agent-tooling-84n3.15` drops the `set-state` row; `update --status` goes with the pass-through | `agent-tooling-84n3.19` |
| `agent-tooling-9nx` (deny rows match Issue text that names a denied word) | the rows that caused it go with the old spellings, and the Verbs take free text only in files | `agent-tooling-84n3.19` |

`agent-tooling-u9n.30` (the Wrappers own the waiting label) is settled
only in part: `agent-tooling-84n3.9` (bdw issue human-input) sets and
removes the label on Beads, and `agent-tooling-84n3.17` (the skills
teach the Verbs) takes its declaration out of this repo's Tracker
Schema. Its ghw and fjw halves are built elsewhere, so it stays open and
the rebuild does not close it.

## Rollout

The order is the one the maintainer ratified for every Wrapper
([use-issues proposal](../use-issues/2026-11-13-proposal.md), the plan's
order for a tool slice): skills install machine-wide and Permission rules
are per repo, so the new Verbs ship beside the old spellings, with a
canonical rule set to generate from; every consumer's Permission rules
are regenerated; only then do the skills change and the old spellings
retire.

1. **Side by side.** While the Verbs are being built, a first word of
   `help`, `orient`, `issue`, or `tracker` goes to the Verb table, and any
   other first word goes to the pass-through as today. bd has no command
   named `orient`, `issue`, or `tracker`, so no spelling changes meaning.
   `bdw help` with one of the four words answers from bdw's own pages,
   and with any other word from bd's, until the pass-through goes. All of
   this lands on the agent integration branch `integrate/grammar-bdw`.
2. **The canonical rule set** (`skills/use-bd/rules.json`) is rewritten
   for the Verbs and keeps, in a list of their own, the rows for the old
   spellings the skills teach today. Allow rows for old spellings no
   skill teaches go now. Every deny row and every ask row on an old
   spelling stays until the pass-through retires, whether or not a skill
   names it: while `bdw delete`, `bdw sql`, or `bdw update --assignee`
   still reach bd, the rows that stop them stay. Its test reads bdw's help for the Verbs: every Verb
   help lists has a row, and every row outside the old-spellings list
   names a Verb help knows. For the old-spellings list it keeps reading
   the skill text, as today, until the skills stop teaching them.
   Proposed tiers:

   | Tier | Verbs | Today |
   |---|---|---|
   | allow | `help`, `orient`, the reads, `issue create`, `issue comment add`, `issue claim`, `issue release`, `issue move`, `issue edit`, `issue label`, `issue link`, `issue parent`, `issue close`, `issue duplicate`, `issue supersede`, `issue human-input`, `tracker plan` | their old spellings are allowed |
   | ask | `issue any` (all 21 twins bdw has), `issue reopen`, `issue merge`, `issue delete`, `tracker apply`, `tracker prune` | `reopen` is allowed; `delete` is denied; releasing another Actor's claim (`unclaim --force`) and setting a custom kind are asked for; the other twins' old spellings are the default Verbs' own, which are allowed; `merge` and `tracker prune` have none |
   | deny | raw `bd` and `beads`, by name and by install path; and, until the pass-through retires, every old spelling denied today | the same |

   The allowed writes all make the check on whose Issue it is, or only
   add. A repo that wants more, a triage run that may relabel any Issue
   say, allows those twins in its own layer.
3. **This repo's rules** are regenerated from it in the same change.
4. **Every other consumer's rules** are regenerated from the new set.
   The rows are text, and a row for a Verb that is not installed yet is
   harmless, so this needs the rule set and not the install. A consumer
   has more to change than its rules, and each is its owner's: its own
   `PRIME.md` and `TRACKER.md` text that teaches an old spelling or
   declares `human`, its own pass that labels its open Issues, and the
   fact that an old spelling exits 2 once step 8 is installed. Each
   consumer's owner is handed that list with the regenerated rules, and
   step 8 is not installed before each has it.
5. **The skills, `PRIME.md`, and the docs** move to the Verbs: the Beads
   lists under "Today's spellings" in create-issue and work-issue give way
   to `bdw help`, and use-bd stops teaching bd's commands.
6. **The platform's pull request to `main`** carries 1 to 3 and 5: a bdw
   whose every grammar Verb works, with the pass-through still beside it.
   The maintainer merges it and installs it.
7. **The pass that labels the open Issues** runs, which needs the
   installed bdw. Until it has, `--state=` matches nothing, so an agent
   takes its queue from `--ready=yes` alone and judges each Issue's state
   from the Issue itself, as `TRACKER.md` has it do today. The skills keep
   that sentence until the pass is done.
8. **The pass-through retires:** the code, the old rows, use-bd's
   remaining bd text, and the Known gap in [index.md](index.md). It
   lands on an agent integration branch like the rest, with the
   `TRACKER.md` sentence that step 7 makes untrue, and reaches `main` in
   one more pull request, the maintainer's to merge. That is when
   ADR 0030 holds.

**While the pass-through remains,** an old spelling can leave an Issue
outside the rules above. `bdw create --parent` copies the parent's state
label and `human` to the child. `bdw close` leaves the state label and
sets no Close Reason label. `bdw note` writes where `issue show` shows it
only under `beads`. `bdw gate create` opens a gate that stops
`issue close`. Each is put right by the next Verb that names a state, or
shown by `tracker plan`. The window is kept short for that reason: from
step 6 on, no skill teaches an old spelling, and step 8 does not land
while `tracker plan` shows an open Issue without exactly one state label.

## The breakdown

The Issues, in the order they are done. Each is sized for one session
and lands as one pull request into the agent integration branch, with
these exceptions: order 16 is wide and may carry into a second session;
order 15 is one change per consumer repo, each its owner's to take;
order 17 is the maintainer's merge and install; and order 18 is writes
to the tracker. "After" is a blocking link in the tracker.

| # | Issue | What it delivers | After |
|---|---|---|---|
| 1 | `agent-tooling-84n3.3` | Tests that run real bd against a scratch database and answer [Not yet tested](#not-yet-tested) | |
| 2 | `agent-tooling-84n3.4` | bdw walks the shared Verb table beside the pass-through; the `cli/lib/beads/` package and its bd runner; `help`; the refusals of Verbs omitted or not built yet; `docs/projects/bdw/design.md` | `agent-tooling-u9n.29` (the shared Verb table and parser), which has landed |
| 3 | `agent-tooling-84n3.5` | `orient` and `issue show`; the Tracker Schema as bdw reads it; the Stand-in Labels' names | 2 |
| 4 | `agent-tooling-84n3.6` | `issue list`, with ready work, and `issue search` | 1, 3 |
| 5 | `agent-tooling-84n3.7` | `issue create` and `issue comment add`; the label arithmetic | 1, 3, `agent-tooling-u9n.37` (the grammar and the shared Verb table take bdw's proposed changes, once ratified) |
| 6 | `agent-tooling-84n3.8` | `issue claim`, `release`, `move`, and their twins; the check on whose Issue it is | 5 |
| 7 | `agent-tooling-84n3.9` | `issue human-input request` and `clear`, and their twins | 6 |
| 8 | `agent-tooling-84n3.10` | `issue edit` and `issue label`, and their twins | 6 |
| 9 | `agent-tooling-84n3.11` | `issue link` and `issue parent`, and their twins | 6 |
| 10 | `agent-tooling-84n3.12` | `issue close` and `issue reopen`, and their twins | 6 |
| 11 | `agent-tooling-84n3.13` | `issue duplicate`, `supersede`, `merge`, `delete`, and their twins | 10 |
| 12 | `agent-tooling-u9n.23` (check that a repo's Beads holds what its Tracker Schema declares) | `tracker plan` | 3 |
| 13 | `agent-tooling-84n3.14` | `tracker apply`, `tracker prune` | 1, 12 |
| 14 | `agent-tooling-84n3.15` | The canonical rule set for the Verbs, its test on bdw's help, and this repo's rules | 4, 7, 8, 9, 11, 13 |
| 15 | `agent-tooling-84n3.16` | Every other consumer's rules regenerated | 14, `agent-tooling-zk3d` (record which repos consume the canonical rule set) |
| 16 | `agent-tooling-84n3.17` | The skills, `PRIME.md`, `CLAUDE.md`, `TRACKER.md`, and the docs teach the Verbs | 14 |
| 17 | `agent-tooling-84n3.18` | The platform's pull request is on `main` and installed: the maintainer's act | 15, 16 |
| 18 | `agent-tooling-84n3.2` (every open Issue carries its Issue State label) | The labelling pass | 17 |
| 19 | `agent-tooling-84n3.19` | The pass-through retired | 18 |

## Decisions for the maintainer

The plan above takes the proposed answer to each, so the first Issues do
not wait on them; a different ruling changes the Issues named. One
ruling gates work: `issue create` (order 5) waits on the flag in
decision 7, and every Verb that writes is built after it, so orders 6
to 11 and 14 to 19 wait behind that ruling too.

1. **May the test suite run real `bd` against a scratch database?**
   - Today: raw `bd` is denied to agents, and every bdw test uses a fake
     bd.
   - Proposed: one test file runs real bd in a temporary directory, only
     when an environment variable asks for it, so the ordinary suite
     never does. An agent that runs it is prompted, as for any Python
     call.
   - Scenario: a session working `agent-tooling-84n3.3` needs to know whether a closed
     Issue takes a label. It writes the test, asks to run it, and the
     answer is pinned for the next bd upgrade.
   - Why: the behaviours under Not yet tested are unknown, ADR 0030 asks
     that a bd upgrade be checked against every Verb, and the other way
     to learn them is to file and close probe Issues in the real tracker.
   - If not: the maintainer runs the probes by hand, and `agent-tooling-84n3.3` becomes
     a list of commands for them.
2. **The rulings on the three use-bd Issues.**
   - Today: `agent-tooling-aio.4`, `aio.5`, and `aio.6` are open, each
     blocked on this scoping, and use-bd's Status lists each as `planned`.
   - Proposed: close each as superseded, as the table above says, with
     the sections of use-bd's version-one proposal they implement.
   - Scenario: a session looking for work finds `aio.5` ready once this
     scoping closes, and builds `bdw file graph`, a Verb the grammar has
     no place for.
   - Why: each asks for something the grammar already gives in another
     shape, or rules out.
3. **bd operations an agent can no longer reach.** Four are in use:
   - *Pull-request gates.* Today: an agent opens a gate on an Issue whose
     pull request is open, and `bdw gate check` closes the gate after the
     merge. Proposed: the Issue is released into the review state, and
     whoever merges closes it. Scenario: a pull request merges while
     nobody is working; today the next session's `gate check` frees the
     Issue to be closed, and after the rebuild the Issue sits in review
     until the merging session or a triage pass closes it. Why: the
     review state already keeps the Issue out of a builder's queue, and a
     gate also blocks closing.
   - *Metadata and the design field.* Today: an agent records an Issue's
     branch with `bdw update <id> --set-metadata=branch=<name>`.
     Proposed: it writes the branch in the description's pick-up note.
     Why: a metadata Verb would be bdw's alone, and the pick-up note
     already says where the work stands.
   - *`bdw prime`.* Today: it prints `.beads/PRIME.md`, and bd's own
     text where the file is missing. Proposed: an agent reads the file.
     Scenario: a session starts in a repo whose `PRIME.md` was never
     written; today `bdw prime` teaches it raw `bd` commands that its
     rules deny, and after the rebuild use-bd points it to `bdw help`.
     Why: printing a file needs no Verb, and bd's fallback text is wrong
     for every agent.
   - *`bdw heartbeat`.* Today: use-bd's quirks file says to run it while
     a claim is held for long. Proposed: nothing renews a lease, and a
     claim holds until released. Scenario: a session holds an Issue for
     a day and never runs it; today and after the rebuild nothing
     happens to its claim. Why: in bd 1.3.0 a lapsed lease changes
     nothing that was observed, so renewing it is a step with no effect.

   The rest of the dropped rows are allowed today and taught by no skill.
4. **Which `TRACKER.md` bdw reads.**
   - Today's rule: "bdw reads the `TRACKER.md` of the workspace it stands
     in, which is the repo whose `.beads/` it already uses". bdw reads
     none yet.
   - Proposed: the file beside the database, so the primary checkout's
     from any worktree.
   - Scenario: a session on a branch that adds an Area Label files an
     Issue with it. bdw refuses the label until the branch has merged and
     the primary checkout is up to date.
   - Why: the database is shared, so one file should govern it.
   - The other ways: the worktree's own file, which makes enforcement
     depend on the branch; or the default branch's committed copy read
     through version control, which is reviewed text as on a forge, at
     the cost of bdw depending on it and on knowing the default branch.
5. **Notes stay, and new log entries are comments.**
   - Today: the skills append to the notes field (`bdw note`), and 148
     Issues have notes.
   - Proposed: every new entry is a comment; the notes stay, readable
     under `beads`. No migration. This needs grammar change 1.
   - Scenario: an agent reads an Issue whose rulings are in its notes. It
     finds them in `issue show` under `beads.notes`, and adds its own
     entry with `issue comment add`.
   - Why: a comment has an ID, an author, and a time, and a note has
     none.
6. **The tiers of the canonical rule set.**
   - Today: `bdw reopen` is allowed, `bdw delete` is denied, and changing
     another session's Issue is allowed by the same rows as changing
     one's own.
   - Proposed: the table under Rollout. `issue reopen` moves from allowed
     to asked for; `issue delete` from denied to asked for; every
     `issue any` twin, `issue merge`, and the two writing `tracker` Verbs
     are asked for.
   - Scenario: an unattended triage pass relabels an Issue it did not
     file. Under the canonical set the call is asked for, which an
     unattended session cannot answer, so a repo that runs such passes
     allows those twins in its own layer.
   - Why: ADR 0031 (risky operations ship as Verbs, and Permission rules
     decide who runs them) has a rule set carry the safety that omission
     used to.
7. **Grammar changes 4 to 7,** which bind ghw and fjw as well. Each is
   stated under [Changes to the grammar](#changes-to-the-grammar).
   - *A close removes the waiting mark.* Today: the grammar says nothing
     of the mark on a close. Proposed: every Verb that closes removes
     it. Scenario: an Issue marked as waiting on a person is closed as
     rejected and reopened a month later; without the rule it stays out
     of ready work, waiting on nobody. Why: nobody asked again.
   - *Exit 5 for a stop part way; exit 0 for what already holds,
     answered before the check on whose Issue it is.* Today: the grammar
     says a compound Verb is safe to run again and reports which steps
     landed, and names no exit code for either case. Proposed: the
     Exit-code contract's codes, for every Verb with more than one
     write. Scenario: `issue merge` closes two of three Issues and
     is killed; the caller runs it again. Its claim on the two ended
     when they closed, so a Verb that checked first would refuse the
     second run. Why: a caller branches on the code, and a re-run has to
     be able to finish.
   - *`issue create --discovered-from=<issue>`.* Today: no flag; the
     link is a second call, `issue link add`. Proposed: the flag.
     Scenario: a sub-agent under the fallback Actor ID files work it
     found. With the flag the link is recorded at filing. As a second
     call, `issue link add` is refused and the provenance is lost. Why:
     149 Issues here carry the link, and filing is the one write the
     fallback Actor ID may make. This is the one change that alters a
     usage line and the shared Verb table, and `issue create` waits on
     it.
   - *Three silences filled.* Today: the grammar does not say whether an
     empty description is accepted, what `issue merge` does with the
     children and links of an Issue it closes, or what an Issue with no
     recorded state reads as. Proposed: refused; left where they are and
     listed; no state. Scenario: two builders, of bdw and of ghw, each
     decide the merge case their own way, and a skill that names
     `issue merge` means two things. Why: the grammar exists so that one
     name has one meaning.
8. **The order of the install and the consumers.**
   - Today's rule: the ratified order above, consumers' rules before the
     skills change.
   - Proposed: keep it. Every other consumer's rules are regenerated
     from the branch's rule set before the platform's pull request is
     installed, and the pass-through retires in a second pull request.
   - Scenario: the skills install on a machine where another repo's rules
     have not been regenerated. An unattended session there is taught
     only Verbs its rules do not allow, and stops.
   - The cost: the platform's pull request waits on the list of consumers
     (`agent-tooling-zk3d`) and on a change in each of those repos.
   - The other way: install first and regenerate after, accepting
     prompts, and blocked unattended sessions, in those repos meanwhile.
9. **The separator in a Stand-in Label's name,** one ruling for every
   Wrapper.
   - Today: no Wrapper sets one, and the grammar names no form.
   - Proposed for bdw: a colon (`state:needs-triage`), as
     [Stand-in Labels on Beads](#stand-in-labels-on-beads) argues. ghw
     proposes a colon, and fjw a slash, for Forgejo's exclusive labels.
   - Scenario: an agent that moves between a Beads repo and a Forgejo
     repo filters by state. With `issue list --state=` it names a token
     on both and never sees the label. Only a person reading labels, or
     a tool outside the Wrappers, sees the difference.
   - Why a colon on Beads: it is bd's own form, this repo's Area Labels
     use it, and Beads has no exclusive labels for a slash to switch on.
     bdw can follow a slash if one form is wanted everywhere.
10. **Closing seven Issues the rebuild settles.**
   - Today: seven open Issues each ask for something the rebuild
     delivers in another shape, and each would be ready work for a
     session that does not know that.
   - Proposed: each is closed when its answer is on `main`, by the Issue
     that the table under
     [The three use-bd Issues](#the-three-use-bd-issues-this-overlaps)
     names, and until then carries a blocking link to that Issue and a
     note that says what settles it.
   - Scenario: a session picks up `agent-tooling-3lo` (decide the lease
     procedure) and writes a heartbeat procedure into use-bd while
     another builds `issue claim` to ignore the lease.
   - Why: the answers are design the rebuild already makes, and two
     sessions answering one question differently is the cost of leaving
     them open and unlinked.

## Alternatives ruled out

- **bd's `set-state` for the state label.** It swaps the label in one
  step and files an event Issue for each change, which every list would
  then have to leave out.
- **Legacy notes shown as the first comment.** One field would look like
  a comment with no author and no time, and `--comments=<n>` would drop
  the whole log of an older Issue.
- **Moving the notes into comments.** 148 Issues rewritten, most of them
  closed, each note arriving as one comment written by the session that
  moved it.
- **A Verb for metadata.** It would be a bdw-only Verb, or one the forges
  have to fake with a marked comment. A commit's trailer already ties work
  to its Issue.
- **bd's own ready query with label filters added.** It still lists a
  Branch Issue that has open children.
- **A bdw check that only an epic takes children.** The maintainer ruled
  that no kind is designated; if bd itself refuses, bdw says so.
- **Passing `--force` to `bd close`.** An open gate is a person's to
  resolve, and the grammar has no way for the caller to ask for it.
- **Closing first and labelling after.** Whether a closed Issue takes a
  label is not known, and a close with no Close Reason label is the gap
  this rebuild exists to end.
- **The worktree's own `TRACKER.md`.** What is enforced on the shared
  database would then depend on the branch a session stands on.
- **Probing bd by filing Issues in the real tracker.** The probe Issues
  stay in the tracker for good, and the answers are not pinned for the
  next upgrade.
- **One cut-over with no window.** Every consumer's agents are prompted
  or blocked from the install until its rules are regenerated.
