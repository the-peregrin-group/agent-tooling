# The Verb grammar: paper checks, 2026-12-31

This document captures state as of 2026-12-31. For current state, see
[index.md](index.md) and [proposal.md](proposal.md). The
[addendum of 2027-01-01](2027-01-01-paper-checks-addendum.md) says how far
these checks still hold and corrects five of their entries.

Before any Wrapper was built on the Verb grammar, its draft was checked on
paper four ways. This records what was checked, how, and what was found.
It is the evidence for two acceptance criteria of `agent-tooling-u9n.27.1`
(decide the shared issue-Verb grammar and write its document): each Verb
checked on paper against Beads, GitHub, and Forgejo and against a walk
through each moment skill, and Permission rules for a read, a routine
write, and a higher-tier write shown expressible as prefix rules.
Capitalized terms are defined in [`LEXICON.md`](../../../LEXICON.md).

## What was checked and how

Four paper checks read the draft of [design.md](proposal.md) (since renamed
`proposal.md`) as it stood on
2026-12-31. None wrote to a tracker.

| Check | What it read | Limits |
|---|---|---|
| Beads (bd 1.3.0 through bdw) | bd's help page for every command a Verb maps to; live read-only data (all 273 Issues, plus history, comments, kinds, statuses, labels, config, and gates); a few reads run to compare behaviour; the skills and docs in this repo | Nothing was written, so whatever only a write would show is untested |
| GitHub | GitHub's REST and GraphQL reference, its role tables, four 2026 changelog entries, the local `gh` 2.101.0 help, and this repo's ghw code and docs | No live API call. The reference pages were read through a fetch that summarizes, so a detail can be off and "not on the page" can be a miss. Two changelog entries were seen as search results only |
| Forgejo | Forgejo's published API description and its source, both at the head of development (a version 17 development build); public docs and release notes; this repo's fjw code and docs | No request to any Forgejo server. The head of development is not the server version in use, and an older server may lack what was read |
| Moment skills | Every issue operation in create-issue, work-issue, breakdown-issue, triage-issues, and setup-issue-tracker, with what know-issues and use-bd add: 131 operations, each matched to a usage line in the draft | Read-only; nothing was run against a tracker |

Several GitHub facts below date from 2026, newer than this repo's docs
assume, and each wants one live check. Everything left unconfirmed is under
[What was not verified](#what-was-not-verified).

## Result in brief

The draft names 49 Verbs: `help`, `orient`, 3 reads, 26 `issue` writes, 15
`issue any` twins, and 3 `tracker` Verbs.

| Platform | Can do | Cannot do | Notes |
|---|---|---|---|
| Beads | 43, of which 8 only partly | 4: `issue comment edit`, `issue comment delete`, and their two twins | The other 2, `issue move` and its twin, are possible on Beads and left out by the Tracker Schema's present decision. "Partly" means the `<state>` argument or part of the Verb's meaning has nowhere to go today |
| GitHub | 49 | 0 | `issue delete` only narrowly: an admin on an organization that has enabled deletion, or the owning personal account itself |
| Forgejo | 46 | 3: `issue parent set`, `clear`, `create` | About 30 of the 46 set a label and so need write access to the repo's Issues unit, more than the read access fjw recommends today |

## Every Verb against every platform

| Verb | Beads | GitHub | Forgejo |
|---|---|---|---|
| `help` | bdw's own pages; bd's reference is no longer reachable | local, no call | local, no call |
| `orient` | Tracker Schema plus bd's kinds, statuses, and labels in use | labels, the linked board and its fields, the Tracker Schema file | label registry, whether dependencies are on, the Tracker Schema file; no board |
| `issue show` | yes; comments and short links must be asked for; notes are a separate field | yes; a board's state is one more read | yes; a pull request's number answers too |
| `issue list` | partly: no `--state=`; `--close-reason=` only once Stand-in Labels exist; ready filtered in code | yes; `--claimed=` and `--ready=` need comment reads | yes; `--parent=` refused; `--claimed=` and `--ready=` cost a read per Issue |
| `issue search` | bd's query: titles and descriptions, open and closed; bdw ranks | titles, descriptions, comments; 30 searches a minute | titles, descriptions, comments; query lines are parsed |
| `issue create` | partly: `<state>` has nowhere to go | yes; labels dropped silently without push access; several requests on a board repo | yes with write access; under read access labels are dropped silently; `--parent=` refused |
| `issue comment add` | yes (notes or comments undecided) | yes; notifies subscribers | yes; refused on a locked issue |
| `issue comment edit` | impossible: bd has no command | yes, by numeric comment id | yes, by repo-wide comment id |
| `issue comment delete` | impossible: bd has no command | yes; permanent | yes; the id must be checked to be a comment |
| `issue claim` | bd's own, atomic; a repeat claim by the same Actor succeeds; five-minute lease | a comment; not atomic; never expires | a comment; not atomic |
| `issue release` | partly: clears the claim and resets bd's status; state in the note only | removes the claim, moves, posts the note; three or four requests | claim removal under read access; the move needs write access |
| `issue edit title` | yes | yes | yes |
| `issue edit body` | yes | yes; must keep the filer's marker | yes; must keep the filer's marker |
| `issue edit kind` | yes; bdw refuses bd's undeclared kinds | label swap in two requests, or an issue type | label swap; one call with exclusive scoped labels |
| `issue edit priority` | yes; bd has exactly five levels | label, board field, or issue field | as kind |
| `issue label add` | yes; any string becomes a label, so bdw checks the schema | yes | yes; an unknown name is dropped silently |
| `issue label remove` | yes | yes | yes, by label id |
| `issue link add` | yes; bdw always passes the type | `blocked-by` and `relates-to`, both native | `blocked-by` only, and only where the repo has dependencies on |
| `issue link remove` | yes; bd takes no type, so bdw checks it first | yes | yes |
| `issue parent set` | yes; the Issue ID keeps its old shape | sub-issues: one parent, 100 children, eight levels | impossible: no sub-issues |
| `issue parent clear` | yes | yes | impossible |
| `issue parent create` | partly: not atomic; a re-run files a second parent | create, then one add per child; a re-run needs a marker | impossible |
| `issue move` | possible; left out by the Tracker Schema's present decision | board `Status` or a label swap, then the note | state label swap |
| `issue close` | the label, then bd's close with the reason file; refused on an open gate | GitHub's close reason, label, comment, board; up to four requests | label, comment, close; refused while a blocker is open |
| `issue reopen` | partly: `<state>` has nowhere to go | yes | yes |
| `issue duplicate` | bd's own link and close; bd takes no reason | native link and exact close reason in one request | a comment naming the other Issue, then the close |
| `issue supersede` | bd's own link and close; bd takes no reason | nearest close reason and a comment | a comment naming the successor, then the close |
| `issue merge` | rewrite the survivor, mark each other Issue a duplicate | rewrite the survivor, close the others as duplicates | rewrite the survivor; comment, label, and close each other Issue |
| `issue human-input request` | label, gate, note, release: four writes | label, note, release | label, note, release |
| `issue human-input clear` | resolves the gate, removes the label | removes the label | removes the label |
| `issue delete` | yes; orphans dependents and rewrites references in linked Issues | narrowly (see Result in brief) | repo admin; the same route deletes a pull request |
| `tracker plan` | yes; cannot report a missing label, since bd has no registry | labels and the linked board | labels |
| `tracker apply` | partly: only custom kinds and statuses exist as structure | labels and board fields; no way to name the board | creates and edits labels |
| `tracker prune` | partly: strips the label from every Issue that carries it | deletes labels; removes options after moving their items | deletes labels, from pull requests too |
| the 15 `issue any` twins | as the default Verb; `release` is bd's forced release; `move` left out; the two comment twins impossible | as the default Verb: GitHub sees one account either way | as the default Verb: Forgejo sees one account either way |

## Findings

Each finding names the check it came from, and one that two checks both
made is listed once. The headings sort them by what was done with them.

### Corrected in the design

Wrong or silent in the draft; [design.md](proposal.md) is corrected the same day.

**The Beads column of the platform table** (Beads check):

- `issue claim`: left out that a repeat claim by the same Actor succeeds
  silently, so two agents sharing an Actor ID cannot be told apart, and
  that the claim carries a five-minute lease no Verb renews. In the live
  data a lease that lapsed weeks earlier had changed nothing.
- `issue release`: bd also resets its own status to open.
- The parent Verbs: the Tracker Schema marks no kind as holding children
  (the skill walk found the same), and bd's help states no such limit.
- Link types: the three named are a chosen subset of the ten bd accepts.
- `issue duplicate` and `issue supersede`: bd's commands take no reason,
  and all nine such Issues in the data have an empty close reason.
- `issue search`: bd has a query that matches titles and descriptions,
  open and closed. Matching in bdw meant a 1.3 MB read for 273 Issues.
- `issue close`: the order of the two writes matters, since whether a
  closed Issue takes a label is untested; and a child inherits its
  parent's labels at filing, Stand-in Labels included.
- The `tracker` Verbs: Beads has no label registry, only labels in use,
  and its priorities are fixed at five levels.

**The GitHub column** (GitHub check): GitHub has a native duplicate link
with an exact `duplicate` close reason, set in one request, and a native
relates-to link, a type Beads shares. Three of the four default Close
Reasons have an exact GitHub reason; `superseded` shares one with
`rejected`. Both links are still to be confirmed against the live API by
`agent-tooling-fyxo.1` (scope ghw's issue Verbs).

**The Forgejo column** (Forgejo check):

- Search is native and covers titles, descriptions, and comments. The
  risk is that a query line is parsed: bare words are fuzzy, there are
  operators, and a filter word overrides the open-or-closed setting.
- A close is refused while a blocker is open, as are `issue duplicate`,
  `issue supersede`, and `issue merge`; help points to `issue link remove`.
- Exclusive scoped labels replace: the server swaps out the other label
  in the scope and does not refuse the second.
- The delete route also deletes a pull request, so the Verb needs a guard.

**Verbs and arguments:**

- `issue label remove` took only a declared label, so it refused the
  undeclared label a triage pass exists to remove (skill walk).
- `issue parent create` had no label or parent flags, so under a schema
  that requires a label of every Issue it could not file (GitHub check,
  skill walk).
- `<comment>` had no defined form, and `issue show` did not promise
  comment ids. On both forges it is a numeric id on a route that carries
  no Issue number (GitHub and Forgejo checks).
- `issue search` had no cap on query lines (GitHub allows an identity 30
  searches a minute), a line could reach outside `<where>` with a
  qualifier, and the draft did not say what a hit shows or whether a cut
  is reported (GitHub and Forgejo checks, skill walk).
- `issue merge` did not say which Close Reason and what reason the closed
  Issues get (GitHub check, skill walk).
- `issue comment edit` and `delete` refused only a claim comment. On a
  forge a Wrapper also writes, as comments, a duplicate's link, who a
  waiting Issue waits on, move and release notes, and filing markers
  (skill walk).
- The release note and the pick-up note both said where the work stands
  (skill walk).
- "Kind of act" understated `tracker apply`, which rewrites existing
  labels, and `issue link add` for a blocking link, which can hide work
  (Forgejo check, skill walk).
- The link to `index.md`, which did not exist when the checks ran, and the
  split Verb, which the design did not mention (Beads and GitHub checks,
  skill walk).
- Two Verbs both fit in ten places, and the design names the one a skill
  uses where it can: handing work to review; waiting on a person;
  duplicate, supersede, or merge; a parent at filing; an Issue whose
  open-or-closed disagrees with its recorded state; a claim with or
  without a move; an unclaimed Issue that is not the caller's; removing a
  child; writing the triage digest; and checking conformance (skill walk).

### Proposed in the design, for the maintainer to ratify

- **What `issue list` and `issue show` return.** The draft defined filters
  and no output. Unless a row holds links, parent, claim, and times, a
  triage pass runs `issue show` on every Issue and reads every comment.
  Proposed: row fields, exact times, an order, a reported cut, several
  Issues per `issue show`, a bound on comments (skill walk, GitHub check).
- **The caller's own claims, and its Actor ID in `orient`.** An agent told
  to release everything it holds before stopping could list everyone's
  claims but not its own, and no Verb told it its Actor ID (skill walk).
- **One definition of ready work.** On Beads a gate keeps a waiting Issue
  out of ready work. On the forges the mark is a label and the request
  releases the claim, so a waiting Issue read as ready. The proposal
  leaves it out everywhere (GitHub and Forgejo checks, skill walk).
- **A dependency carried at filing.** As a second call, it leaves the new
  Issue unblocked and ready until it lands (Beads check, skill walk).
- **`issue close` on an Issue already closed with no Close Reason.** A
  pull request that closes on merge, and a person closing in the forge's
  own interface, leave no Close Reason and a stale state, and no Verb
  repaired that (GitHub and Forgejo checks, skill walk).
- **`orient` before a Forge identity is registered.** Setup's first step
  runs `orient`, which takes an identity, before one exists (skill walk).

### Put to the maintainer as decisions

A problem in something already decided, or a choice the design cannot make
alone.

- **Whose Issue it is** (Beads check, skill walk). The caller's Issue is
  one it claimed or filed, so a filer passes the check on an Issue someone
  else has claimed, and plain `issue release` could drop that claim.
  `issue any` has one grade for "unclaimed and not mine" and "claimed by
  another", so a triage run allowed the twins may rewrite work in flight.
  Delete, merge, reopen, link, and parent have no check while close does,
  and the skills ask that a reopen need more authority than a close.
  Decided the same day and written into the design: a filer yields to
  another Actor's claim; `issue release` gives up only the caller's own
  claim; a twin refuses an Issue another Actor has claimed, with
  `issue any release` the one way through; and the check and a twin
  extend to the link, parent, merge, reopen, and delete Verbs.
- **Waiting on a person** (Beads and GitHub checks, skill walk). The only
  way to set the mark releases a claim, and the twin does not say whose.
  The agent that asked gave up its claim and so cannot clear its own
  mark. On Beads the gate also blocks closing, and `skills/use-bd/SKILL.md`
  makes clearing it the person's act.
  Decided the same day and written into the design: the Verb releases
  only the caller's own claim; the mark is a label on every platform,
  with no gate on Beads, and ready work leaves a marked Issue out; and
  the session that takes the work up again claims the Issue, then clears
  the mark.
- **A closed-set value with a space in it** (skill walk). `Needs Triage`
  has three shell spellings, so no one prefix rule pins it. Decided the
  same day and written into the design: a command names a value by its
  token, the name in lowercase with spaces turned into hyphens
  (`needs-triage`), and a Wrapper accepts nothing else.
- **The claim and the move** (GitHub check, skill walk). The default Issue
  State Diagram says a claim moves a Leaf Issue; the grammar's claim names
  no state, so a pick-up is two calls. A release must restate a state the
  caller may not know, and a stale value moves the Issue. Decided the same
  day and written into the design, to be tried: a claim names the Issue
  State the Issue is worked in, as a release names the one it is left in.
  The restated value, and the risk of a stale one, were accepted.

### Handed to the Wrapper scoping tasks

Platform matters the grammar does not settle. Each scoping task answers
them and brings any Verb it needs back into the shared grammar.

**bdw, `agent-tooling-84n3.1` (scope the bdw rebuild)** (Beads check, skill
walk):

- **Where an open Issue State lives on Beads** (Beads check, skill walk).
  `issue move` is left out by the Tracker Schema's present decision, which
  waits on `agent-tooling-c86` (status-gated Issue lifecycle on Beads),
  not by a platform limit. Until then the `<state>` of `issue create`,
  `release`, `reopen`, and `parent create` and the `--state=` filter are
  undefined on bdw, and an Issue released into review reads as ready
  work. Custom statuses collide with bd's claim, which forces the status.
- **Notes or comments on Beads** (Beads check). Beads has two logs, and
  practice is notes: 144 Issues use them and 2 use comments.
- bd operations with no Verb: pull-request gates and the gate check;
  metadata for the branch, pull request, and document pointers; the design
  field; `prime`; `find-duplicates`; the claim lease and `heartbeat`; the
  setup calls; and bd's own help, the skills' reference for flags.
- bd's force flags (`bd delete` only previews without one, and bd refuses
  to close on an open gate), and the compound Verbs, which are not free to
  re-run: a second run files a second parent or opens a second gate.
- Label inheritance at filing, which gives a child its parent's state,
  Close Reason, and waiting labels; and the atomic claim transfer bd has
  and the grammar cannot reach.
- Existing data: 5 undeclared labels on 14 Issues, 131 closed Issues with
  no Close Reason label, links of types outside the three, and filer
  Actor IDs in two shapes or missing.
- `issue link` must refuse bd's parent, duplicate, and supersede types and
  check a link's type before removing it; `issue show` must ask bd for
  short links, or one read can pass 30 KB.

**ghw, `agent-tooling-fyxo.1` (scope ghw's issue Verbs)** (GitHub check,
skill walk):

- Whether GitHub's issue types and priority field (reported as reaching
  personal accounts on 2026-11-11, unconfirmed) end the case for Stand-in
  Labels for kind and priority there; and the preview issue statuses,
  which may sync with a board's `Status`.
- What a comment-only claim costs to list (a comment read per candidate
  Issue), how a release removes it, and assignees, which it ignores.
- What the `tracker` Verbs must take: which board, whether to create one,
  where items go on a prune, and a preview before `TRACKER.md` merges.
  Deleting a state's Stand-in Label also erases that state from every
  Issue that had it.
- Re-running: a comment is not idempotent, and `issue create` on a board
  repo is several requests, so a safe re-run needs the Wrapper's markers.
- Labels and field values dropped silently without push access; who can
  delete an Issue; the search rate limit; one number series for Issues
  and pull requests; Issues in another repo; notification volume; a token
  per identity; and the stale line in `docs/projects/ghw/design.md` about
  removing a blocked-by link.

**fjw, `agent-tooling-u9n.25` (scope fjw's issue Verbs)** (Forgejo check,
skill walk):

- Label writes need write access to the Issues unit, more than a read
  grant. A create under read access succeeds and drops its labels.
- Scoped label names: only `scope/value` labels are exclusive, and a `/`
  inside a value changes the scope.
- The repo-wide comment id; the index guard on delete; no projects API;
  labels shared with pull requests; the server version actually in use;
  non-blocking link types; and what the skills do where Forgejo has no
  parent Verbs.
- Error answers that mislead: "not found" for a missing permission on
  dependencies, a server error for a repeated link, and an unknown label
  name dropped from a list filter, which widens the result.
- fjw holds one unnamed identity, and `docs/projects/fjw/design.md` still
  rules out an `orient` Verb.

**All three:** how a write that carries no text records the Actor ID on a
forge. The lexicon's Forge identity entry says every write is marked; the
draft marks claims and filings only (skill walk).

### Known and tracked elsewhere

- No Verb records or reads when a triage pass last looked at an Issue, and
  no read gives latest activity with the pass's own writes left out:
  `agent-tooling-2340` (the triage scripts become Wrapper Verbs).
- No Verb registers a Forge identity: outside the grammar; the owner's edit.
- A split Verb: `agent-tooling-yi0j` (add a split Verb, with the manifest
  format it needs).
- Pull requests linked to an Issue: pull-request Verbs are outside the grammar.

### Smaller findings

Each is corrected in the design where a sentence does it, and is otherwise
left to the Wrapper scoping tasks and to the rewrite of the skills that
follows them.

- **`issue list` filters, missing or undefined** (skill walk, GitHub and
  Forgejo checks): several states at once; blocked Issues; unset or
  non-conforming values (no recorded state, two kinds, an undeclared
  label); a closed Issue still recorded in an open state; Branch Issue or
  Leaf Issue; whether `--parent=` means children or all descendants; and
  `--close-reason=` with no `--closed=`, which returns nothing as drafted.
- **A closed state as `<state>`** (GitHub check, skill walk): `issue
  create`, `move`, `reopen`, and `release` take any Issue State, and none
  is said to refuse a closed one.
- **`issue merge` is graded a destruction** (GitHub check), though on
  GitHub the survivor's old description stays in its history and the
  others are closed, not removed.
- **Skill text the grammar leaves behind** (skill walk): "the right to
  file includes the right to edit" holds only within the session that
  filed; no skill says when to supersede; and
  `skills/setup-issue-tracker/github.md` says Forge identity registration
  comes with this grammar.
- **Smaller silences** (skill walk): whether `issue create` refuses an
  empty description and returns the new Issue ID; whether a close ends the
  caller's claim; what becomes of the children, links, and claims of
  Issues that `issue merge` closes; that `issue delete` takes no reason.

## The moment-skill walk

| Skill | Walked | A Verb fits | A Verb with a gap | No Verb | Against a skill's rule | Not a tracker operation |
|---|---|---|---|---|---|---|
| create-issue | 15 | 4 | 10 | 1 | 0 | 0 |
| work-issue | 24 | 8 | 13 | 1 | 2 | 0 |
| breakdown-issue | 15 | 4 | 11 | 0 | 0 | 0 |
| triage-issues | 32 | 9 | 17 | 5 | 1 | 0 |
| setup-issue-tracker | 26 | 8 | 7 | 5 | 0 | 6 |
| know-issues and use-bd | 19 | 4 | 9 | 5 | 1 | 0 |
| Total | 131 | 37 | 67 | 17 | 4 | 6 |

The four against a skill's rule: comments are append-only, yet the grammar
has `issue comment edit` and `delete`; an Issue is closed and not deleted,
yet it has `issue delete` (the design acknowledges both); the only way to
set the waiting mark releases a claim; and the Actor ID is not on every
write. On Forgejo, every breakdown-issue operation that touches a parent
has no Verb. No skill calls the comment edit and delete Verbs, `issue
delete`, `issue any release`, `issue supersede`, or `issue any edit title`.

**setup-issue-tracker.**

- With a Verb: `orient` finds what is there, checks the tracker's built-in
  kinds and priorities, and confirms conformance. The `tracker` Verbs
  preview, create, and delete labels and board options, including the
  Stand-in Labels an owner makes by hand on Forgejo today. `issue create`
  files the backlog with kind, priority, and state in one call. The gaps
  are the `tracker` arguments and the identity `orient` needs (Findings).
- No Verb, rightly: forge access for the machine account, initializing
  Beads, most Beads settings, a board's auto-add workflow, and file and
  git work. Permission rules need no Verb, but the canonical set in
  `skills/use-bd/rules.json` is rewritten, since every Verb name changes.
- No Verb, open: registering a Forge identity, and two agent steps in
  `skills/setup-issue-tracker/beads.md` that lose their bd command
  (turning metrics off, checking that `PRIME.md` prints).

**triage-issues, unattended.** A pass makes 16 kinds of read and 14 of write.

- Reads: 8 are covered (the Tracker Schema, every open Issue, description
  and comments, earlier findings and answers, the waiting queue, overlap
  search, the spread of priorities, the digest). 4 wait on what an `issue
  list` row holds (closed Issues still recorded as open, non-conforming
  values, a claim's holder and age, links). 4 are missing (latest
  activity, when a pass last looked, linked pull requests, Issues with no
  recorded state).
- Writes: 10 are covered (kind and priority, adding a label, a move on
  the forges, close and reopen, links, duplicate and supersede and merge,
  a comment, clearing the waiting mark, the digest's description and its
  comment). Removing an unknown label was refused. Making open-or-closed
  agree with the state is unclear on an Issue closed outside the Wrapper.
  Setting the waiting mark comes with a claim release. Recording that the
  pass looked has no Verb.
- The twins cover a pass: every Verb it needs has a twin or no check. It
  lacks the items above and a grade between "mine" and "anyone's". The
  gain is that the bounded writes (a kind, a priority, a label, a pinned
  state) stay pinnable by prefix.

## Permission rules

Permission rules are literal prefix matches on the command string, so the
grammar is only useful if each grade of act can be granted by a prefix. On
ghw and fjw, `<where>` is `<repo> <identity>`, which sit right after the
Verb's name and so can be pinned; on bdw there is nothing to pin.

- **A read.** `Bash(ghw issue show the-org/the-repo agent *)` grants
  reading any Issue in one repo under one Forge identity, and nothing
  else: every word before the wildcard is fixed, and a read Verb's
  arguments choose what is read, never add to it. `Bash(bdw issue show *)`
  is the Beads form.
- **A routine write.**
  `Bash(ghw issue comment add the-org/the-repo agent *)` grants appending
  a comment to any Issue there. The wildcard covers the Issue and the
  comment file only.
- **A routine write pinned to one closed-set value.**
  `Bash(ghw issue close the-org/the-repo agent done *)` grants closing
  with the Close Reason `done` and no other, because the closed-set
  argument comes before the Issue. A second rule can put `rejected`
  under `ask`.
- **A higher-tier write.** `Bash(ghw issue any *)` under `ask` covers
  every Verb that acts on an Issue that is not the caller's, in one rule,
  because `issue any` is a Verb Group of its own.
  `Bash(ghw issue reopen *)` and `Bash(ghw issue delete *)` under `ask` do
  the same for those Verbs.
- **A deny that holds.** `Bash(ghw issue delete *)` under `deny` cannot be
  reached by another spelling: no flag or argument of another Verb
  deletes.

The examples rest on three things. No flag comes before the Verb's name. A
Wrapper refuses whatever its usage line does not define (the
[Argument contract](../../index.md#argument-contract)). And nothing after
a prefix does more than the prefix promises
([ADR 0032](../../adr/0032-nothing-in-a-command-does-more-than-the-words-before-it-promise.md),
nothing in a command does more than the words before it promise). The
checks found one caveat: a closed-set value with a space in it has more
than one shell spelling, so pinning one needs a single spelling per value,
which was put to the maintainer and decided the same day: a value is
named by one token (see
[Findings](#put-to-the-maintainer-as-decisions)).

## What was not verified

**Beads** (nothing was written):

- Whether another Actor can claim once a lease has lapsed. The refusal
  while a claim is held comes from `skills/use-bd/quirks.md`, not re-tested.
- Whether bd refuses a parent of any kind but an epic, whether it refuses
  to close on open children or a live blocker, and whether a closed Issue
  takes a label.
- After a reopen: where the reason shows, whether bd's close reason is
  cleared, and whether a duplicate or supersede link survives.
- Whether a duplicate can be built from a link and a close with a reason
  file; bd's help does not list the type, though its schema has it.
- Whether setting a custom kind writes the database or the tracked config
  file, and how arbitrary text is quoted in bd's query language.
- Only the first 20 gates were read; all were pull-request gates.

**GitHub** (no live API call; reference pages read through a summary):

- Every 2026 fact: the native duplicate link, and whether its close reason
  is accepted without the other Issue; the relates-to link and whether it
  has left preview; issue types and the priority field on personal
  accounts; issue statuses and their sync with a board's `Status`.
- Roles: which may edit or delete another account's comment, and which
  may edit another's title and description (the pages disagree); the role
  for dependency and sub-issue writes is assumed.
- The claim: that comment ids are ordered by arrival, that a read right
  after a write is current, and that an edited comment notifies no one.
- That a marker hidden in a description survives in what the API returns,
  whether a reopen clears a duplicate mark, how soon a new Issue is
  searchable, and that issue comments have no threaded replies.
- Whether a board's item listing takes the board's filter syntax, whether
  a blocked-by count is of open blockers only, and what a board's built-in
  "item closed" workflow does to the schema's options.

**Forgejo** (head of development; no server contacted):

- Behaviour on the server version in use, and every Forgejo version
  number; the Gitea release numbers are sourced.
- Whether a collaborator's access is one level for all units (inferred),
  and whether the repo's reported permissions show per-unit team access.
- Whether reading an organization's labels needs a token scope fjw lacks.
- That comment ids are ordered; whether a deleted comment leaves a trace;
  whether a scoped label can be removed by name.
- Which version added relevance ranking, and how far the search index
  lags a new Issue.

**Moment skills:** nothing was run, so the walk shows that a usage line
exists for an operation, not that a Wrapper carries it out.
