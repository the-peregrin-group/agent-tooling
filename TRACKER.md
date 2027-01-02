# Tracker Schema

This file is this repo's Tracker Schema: the repo's declared structure for
its Issue Tracker. It holds the repo's Issue Kinds, Issue Priorities, Issue
Label Schema, and Issue State Diagram, and it is the one home for them.
Agents and tooling both read it. The skills say nothing about states beyond
"judge every move against the repo's Issue State Diagram", so everything
needed to judge a move is written here.

Each fact lives in exactly one place in this file:

- The JSON block below holds the Issue Kinds, the Issue Priorities with
  their staleness thresholds, the Issue Label Schema, the Issue States in
  order with each one's open or closed flag and which one is the Entry
  State, the Close Reasons, a colour for every kind, priority, label, and
  state, and the provenance.
- The prose after it holds the state meanings and the transition
  conditions, keyed by state name, and when each Close Reason may be
  given, keyed by the reason's name.

The file is the repo owner's to change. It is a tracked file, changed
through the repo's normal review. It was copied from a shipped default, and
every edit to it is this repo's customization. It is data that grants
nothing, since what an agent may do is decided by Permission rules alone
(a Permission rule is a declared rule that decides whether an agent may take
an action on its own, only with a human's approval, or never).

## What tooling reads

<!-- BEGIN tracker-schema -->
```json
{
  "provenance": {
    "source_repo": "the-peregrin-group/agent-tooling",
    "source_commit": "9132e7601e620a787c984c3230ed83fcccbdc56d",
    "default_path": "skills/setup-issue-tracker/TRACKER.default.md"
  },
  "issue_kinds": [
    {
      "name": "task",
      "meaning": "A unit of work that fits no other kind",
      "color": "c5def5"
    },
    {
      "name": "bug",
      "meaning": "Something is broken or performs incorrectly",
      "color": "d73a4a"
    },
    {
      "name": "feature",
      "meaning": "New feature, system, or capability, or an enhancement or refinement of what exists",
      "color": "a2eeef"
    },
    {
      "name": "chore",
      "meaning": "Maintenance and housekeeping, including work skipped or done poorly earlier: stale docs, test gaps, expedient hacks, dead code",
      "color": "fbca04"
    },
    {
      "name": "decision",
      "meaning": "A decision to make and record",
      "color": "7057ff"
    },
    {
      "name": "epic",
      "meaning": "The kind designated to hold children: a Branch Issue is filed as, or retyped to, an epic",
      "color": "3e4b9e"
    }
  ],
  "issue_priorities": [
    {
      "name": "P0",
      "meaning": "Drop everything",
      "stale_after_days": 1,
      "color": "b60205"
    },
    {
      "name": "P1",
      "meaning": "Most important non-emergency",
      "stale_after_days": 7,
      "color": "d93f0b"
    },
    {
      "name": "P2",
      "meaning": "Standard backlog",
      "stale_after_days": 14,
      "color": "fbca04"
    },
    {
      "name": "P3",
      "meaning": "Opportunistic",
      "stale_after_days": 28,
      "color": "0e8a16"
    },
    {
      "name": "P4",
      "meaning": "Not planned, kept so it is not lost",
      "stale_after_days": 56,
      "color": "cfd3d7"
    }
  ],
  "issue_label_schema": {
    "axes": [
      {
        "name": "area",
        "prefix": "area:",
        "meaning": "The part of the project an Issue concerns",
        "every_issue_carries_at_least_one": true,
        "labels": [
          {
            "name": "area:dev-x",
            "meaning": "Repo-internal developer experience: conventions, licensing, test support, tooling",
            "color": "bfdadc"
          },
          {
            "name": "area:installer",
            "meaning": "The Installer (tooling-install) and the Install Manifest (install.json)",
            "color": "bfdadc"
          },
          {
            "name": "area:skills",
            "meaning": "Shipped skill and agent text",
            "color": "bfdadc"
          },
          {
            "name": "area:wrappers",
            "meaning": "The Wrappers and their shared library",
            "color": "bfdadc"
          }
        ]
      }
    ],
    "labels": [
      {
        "name": "human",
        "meaning": "Waiting on a person",
        "color": "d876e3"
      }
    ]
  },
  "issue_states": [
    {
      "name": "Needs Triage",
      "open": true,
      "entry": true,
      "color": "d73a4a"
    },
    {
      "name": "Needs Scope",
      "open": true,
      "color": "d93f0b"
    },
    {
      "name": "Needs Eng Design",
      "open": true,
      "color": "fbca04"
    },
    {
      "name": "Needs Impl",
      "open": true,
      "color": "0075ca"
    },
    {
      "name": "In progress",
      "open": true,
      "color": "7057ff"
    },
    {
      "name": "In review",
      "open": true,
      "color": "db61a2"
    },
    {
      "name": "Closed",
      "open": false,
      "color": "6a737d"
    }
  ],
  "close_reasons": [
    {
      "name": "done",
      "meaning": "The work it asked for is finished"
    },
    {
      "name": "rejected",
      "meaning": "It was decided not to do it"
    },
    {
      "name": "duplicate",
      "meaning": "Another Issue is the same work"
    },
    {
      "name": "superseded",
      "meaning": "Other work has replaced what it asked for"
    }
  ]
}
```
<!-- END tracker-schema -->

### How the block is delimited

The block sits between two marker lines, each an HTML comment alone on its
line: the one above the block begins with BEGIN and the one below it begins
with END, and both name `tracker-schema`, written exactly as they are above.
The file has exactly one of each. Between them is exactly one fenced code
block, opened by a line that is exactly `` ```json `` and closed by a line
that is exactly `` ``` ``, with nothing else there but blank lines, and the
lines inside that fence are one JSON object. A reader finds the two marker
lines by matching each as a whole line, takes the lines strictly inside the
fence between them, and parses those as JSON. A marker or fence line still
matches when it has trailing whitespace or a CRLF line ending, since
neither can make prose look like a marker; an indented line is not a
marker, since indentation changes what a line means in Markdown. A file
that strays from this form but whose block is still plain to see (an
indented copy of a marker, a fence spelled another way, a stray line
beside the fence) is read anyway, with a warning. One where it is unclear
which block is meant (a marker missing or repeated, no fence or two, a
fence never closed) is reported and never guessed at. Keep any other code
block you add to this file outside the markers.

### What each key holds

- `provenance`: which revision of the shipped default this file was copied
  from, so later changes to the default can be shown against it.
  `source_repo` is the name of the repo that ships the default,
  `source_commit` is the full commit of that repo the copy was made from,
  and `default_path` is the default's path in that repo at that commit.
  "What has the default changed since" is a diff of that path at the
  recorded commit against the default as it is now, whose path may have
  changed since. In the shipped default itself all
  three are `null`, because it is the original and not a copy; in a repo's
  copy all three are set, and a copy in which any is `null` has lost its
  provenance.
- `issue_kinds`: the Issue Kinds, each with its `name`, its `meaning`, and
  its `color`. Every Issue has exactly one, recorded once, in the tracker's
  own mechanism for kind. In this repo that is the Issue's type in Beads, and
  the kinds listed are the Beads types this repo files Issues as. A gate
  (type `gate`) is Beads' record of a wait, not an Issue, and has no kind.
  A kind for design
  documents, planning artifacts, and non-code project work, `meta`, is
  wanted but is not a Beads type here yet (`agent-tooling-aio.7`, convert
  the imported type labels and add a custom meta type); until it is, such
  work takes the listed kind that fits it best.
- `issue_priorities`: the Issue Priorities, listed from highest to lowest,
  each with its `name`, its `meaning`, its staleness threshold,
  `stale_after_days`, and its `color`. Priority answers "what do I work on
  next?". Every Issue has one from filing on, set as best the filer can and
  adjusted later. Staleness is judged from exact timestamps compared with
  the current time, against the threshold each priority level declares, in
  days.
- `issue_label_schema`: the allowed Issue Labels, their meanings, and the
  axes they classify along. `axes` lists each axis with its `name`, the
  `prefix` every label on it begins with, its `meaning`, whether every
  Issue carries at least one label from it, and its `labels`, each written
  in full, as it appears on an Issue, with its `meaning` and its `color`.
  `labels` lists the labels that belong to no axis, with the same keys; a
  repo's own labels that take no prefix go there. An unknown label is a
  mistake to fix, not a new label. Where the tracker has no field for an
  Issue's kind, priority, open state, or Close Reason, its Wrapper records
  each in a Stand-in Label, which it derives from what this file declares
  and sets only through the Verb for that value. A Stand-in Label is not
  an unknown label, and it is never attached or removed by name. The
  labels on the area axis are the repo's own, since the parts of a project
  are that project's, and the repo owner fills them in. While the axis
  lists none, no Issue's labels can conform, so no Issue can be in a state
  later than Needs Triage.
- `issue_states`: the Issue States, listed in the order an Issue normally
  moves through them, which is the order of the Issue State Diagram below:
  "earlier" and "later" there mean earlier and later in this list. Each
  has its `name`, its `open` flag, `true` for an open state and `false`
  for a closed one, and its `color`. Exactly one open state also has
  `"entry": true`: it is the Entry State, where an Issue is filed when its
  right state is not known; the other states need no `entry` key. The
  order and those two flags are the only structure the states have. Every
  Issue is in exactly one state, and whether an Issue is open or closed
  follows from its Issue State.
- `close_reasons`: the Close Reasons an Issue is closed with, each with its
  `name` and its `meaning`. When each may be given is under "Into Closed"
  below, keyed by its name.

A `color`, wherever one appears, is six hex digits with no leading `#`
(`d73a4a`, say), and it is declared like a meaning: where the Issue
Tracker shows the thing (as a label, or as an option on a board), it shows
it in that colour, and bringing the tracker in line with this file brings
the colour too. A tracker with no colours ignores them, and one that
offers only a few named colours shows the nearest. This repo's Issue
Tracker, Beads, has none.

Tools use whatever in the block is valid and warn about the rest: a key
they do not know is ignored, and a mistake in one part leaves the other
parts in use. Only a file in which it is unclear which block is meant, or
whose block does not parse as a JSON object, leaves them nothing to use.

## Issue State Diagram

An Issue State says what kind of expert attention the Issue needs next. The
ready queue is defined by the agent: unclaimed, unblocked Issues in the
Issue States it works.

Terms used below. A Branch Issue is an Issue that holds other Issues as its
children: a project, rather than a unit of work one session finishes. An
Issue is a Branch Issue if it has any children, open or closed, or if it is
meant to hold children, even before it has any. A Leaf Issue is an Issue
that is not a Branch Issue: a unit of work meant to be claimed and finished
in one session. A pass is one session's work on a Branch Issue. A claim
makes it visible that someone is working on an Issue, since one person or
agent advances an Issue at a time; a release gives the claim up.

### What each state means

The states are described in the order the block lists them, the order an
Issue normally moves through them, and "earlier" and "later" below mean
earlier and later in that order.

#### Needs Triage

An Issue is returned here when it is found lacking and where it belongs is
not known. It needs screening, someone to check that it is a real Issue,
classified, with enough in it for scoping to start. A filer who knows the
Issue already meets every bar up to a later state files it there: a small
bug, diagnosed, with a clear fix and no trade-offs to weigh, goes straight
to Needs Impl when its description carries the problem, the reproduction,
the root cause, and the nature of the fix.

#### Needs Scope

It needs scoping: someone to define what is wanted and why, before anyone
designs how to engineer it. That covers the problem and the requirements a
solution must meet and, where the work has them, the product-level
specification of behaviour and the design of the user experience. A repo
whose work regularly needs product design or user experience design as
steps of their own splits this state in its diagram.

#### Needs Eng Design

It needs engineering design, someone to make the design decisions an
implementer would otherwise have to stop and ask about.

#### Needs Impl

The decisions are made and it needs an implementer. Nobody is working on
it.

#### In progress

Someone has claimed it and is implementing it. It needs that implementer to
finish. A Branch Issue is the one exception, described below.

#### In review

The work is finished as far as whoever did it can tell, and it needs
review: someone else confirming it was done well. What review a piece of
work needs, and whether it needs any, is a judgement that depends on the
work. While an Issue is here it is released, and it says what review it is
waiting on.

#### Closed

It needs no attention. Done and rejected are not attention states; they
are Closed plus a Close Reason.

#### A Branch Issue in these states

A Branch Issue's state describes the Branch Issue itself, never the states
of its children. It moves through the same states, read this way:

- Needs Triage, Needs Scope, In review, and Closed mean what they mean for
  any Issue.
- Needs Eng Design: the decisions that span its children are not yet made.
- Needs Impl: it is scoped and designed, and it needs a pass to break it
  down.
- In progress: its open children cover all the work that remains, as far as
  anyone knows. No claim is needed: a
  claim on a Branch Issue marks a pass in flight and never changes its
  state.

A Branch Issue may have children in flight in any open state. Having
children, or children being worked, moves nothing: a Branch Issue whose
first children exist to find out what the rest of the work is stays in
Needs Scope while they are worked.

### When an Issue moves

A transition is taken only when its condition holds, judged by whoever
moves the Issue. A wrong state puts later work on an earlier gap, so when
unsure whether a condition holds, leave the state as it is. An Issue enters
at, or moves directly to, any state whose earlier conditions it already
meets: an Issue that needs no engineering design passes straight through
Needs Eng Design, and a filer who knows an Issue already meets every bar up
to a later state files it there.

#### Out of Needs Triage

To Needs Scope, when all of these hold:

- The universal bar is met: a title that states the outcome; a body that says
  what is known and what is not, with no placeholder text; and an Issue
  Kind, an Issue Priority, and an Issue State, each set as best the
  filer can.
- Its labels conform to the Issue Label Schema.
- It carries a pointer: a code location, an observable behavior.
- For a bug, it says what was observed and what was expected.

#### Out of Needs Scope

To Needs Eng Design, when all of these hold:

- What is wanted is defined, and how it will be engineered is not:
  motivation, beneficiary, criteria, out of scope, constraints,
  adjacencies, and, where the work calls for them, the product behaviour
  and the user experience.
- A Branch Issue states its success criteria and a Leaf Issue its
  acceptance criteria; either may carry the other as well.
- For a bug, it says how to reproduce it, or for an intermittent one what
  was observed, how often, and under what conditions, enough that a
  debugger knows where to start.

Scoping a bug is reproducing it, so there is no separate investigation
state; a repo that works that way adds one to its diagram.

#### Out of Needs Eng Design

To Needs Impl, when an implementer could proceed without further design
input. For a Branch Issue, when the rest of the work could be broken down
without further design input.

#### Out of Needs Impl

A Leaf Issue moves to In progress when someone claims it, or when whoever
already holds a claim on it starts implementing. A claim moves a Leaf Issue
from Needs Impl to In progress and otherwise leaves the state as it is.

A Branch Issue moves to In progress when its scope and design bars are met
and its open children cover all the work that remains, as far as anyone
knows. The test: if every open child closed today, would the pass that
verifies it expect to close it? If more work would still need charting, it
belongs in the earliest state whose bar it does not meet.

#### Out of In progress

To In review, when the work is finished and needs review. Whoever moves it
releases the Issue and says what review it needs.

To Needs Impl, when a Leaf Issue is released with the work unfinished. No
earlier bar failed, so this is not a regression. A Branch Issue released at
the end of a pass stays in the state it is in.

#### Out of In review

To Closed, as "Into Closed" says.

#### Into Closed, from any open state

Every close carries its Close Reason, one of those the block declares;
forge auto-close on PR merge is the one exception. A Close Reason is
given only when its meaning holds and so does its condition here:

- `done`: a Leaf Issue's acceptance criteria hold, or a Branch Issue's
  success criteria have been checked against the outcome by the pass that
  verifies it, and everything that describes the Issue agrees with the
  change. A Branch Issue is never closed merely because its children
  closed.
- `rejected`: nothing beyond its meaning.
- `duplicate`: any context this Issue holds that the other lacks has gone
  to the other Issue first.
- `superseded`: nothing beyond its meaning.

#### Out of Closed

To an open state, when its Close Reason no longer holds (the work
regressed, say, or it was closed unfinished). Every reopen carries its
reason. The Issue returns to the state the rule for a regression, below,
gives.

#### Back to an earlier state, from any open state

A regression is a transition like any other, whose condition is that an
earlier bar turned out not to be met. An Issue may regress to an earlier
state at any time, and no later-stage work goes on top of an earlier
stage's gap. It returns to the earliest state whose bar it does not meet. A
Leaf Issue that meets every bar returns to Needs Impl, or to In progress if
someone holds a claim on it. A Branch Issue that meets every bar returns to
In progress.

### What is not a state

"Blocked" and "waiting on a human" are not states. A blocking dependency
blocks in every state. Waiting on a human is shown by the `human` label, on
every platform. That label is to be a Stand-in Label: one the tracker's
Wrapper creates and sets when an Issue is marked as waiting, and that this
file does not list. Until the Wrappers do that (`agent-tooling-u9n.30`, the
Wrappers own the label that marks an Issue as waiting on a person), the
Issue Label Schema above declares it and it is attached by name.

### Where an Issue State is recorded

An Issue State is recorded once, in the tracker's own mechanism for status
where it has one that can hold these states, otherwise in a label that only
its Wrapper sets. This repo's Issue Tracker is Beads. Beads' status
cannot hold the seven states above: a claim sets it to `in_progress`, and
a release or a reopen sets it to `open`, whatever it was. So the status
records only part of an Issue's state:

- `closed`: the Issue is Closed.
- `in_progress`: the Issue is open and someone holds a claim on it. Claiming
  sets this status and releasing clears it, on any Issue in any open state.
  So the status `in_progress` says only that the Issue is claimed, not that
  it is in the state In progress.
- `open`: the Issue is open and nobody holds a claim on it.

Which of the six open states an Issue is in is recorded in a Stand-in
Label that `bdw` sets at filing and swaps on a claim, a release, a move,
and a reopen. `bdw` does not do that yet (`agent-tooling-84n3.1`, scope the
bdw rebuild), so today it is not recorded anywhere: read it from the Issue
itself, judged against the meanings and conditions above, and set no label
for it by hand. This repo uses no other Beads status.

A Close Reason is recorded apart from the Issue State, in a Stand-in Label
of its own that `bdw` sets on a close and removes on a reopen. `bdw` does not do
that yet (`agent-tooling-84n3.1`, scope the bdw rebuild), so today a close
carries its Close Reason only in the text of its reason.
