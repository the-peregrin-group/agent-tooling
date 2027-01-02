# Documentation

The front door to this repo's documentation. `README.md` is the bootstrap
and the install model; `LEXICON.md` is the vocabulary; `TRACKER.md` is the Tracker
Schema; `TL.md` holds this project's settings for its tech lead session;
`docs/adr/` holds the decisions. Everything else lives under `docs/projects/`, one directory per
project, in the shape `CLAUDE.md` ("Documentation") prescribes: a living
`index.md` with an Overview and a Status table, an optional living
`design.md`, and dated targeted docs. The one exception is a dated audit that spans several
projects, which lives under `docs/audits/`.

## Projects

### Wrappers and the Installer

- [bdw](projects/bdw/index.md): the Wrapper over Beads.
- [fjw](projects/fjw/index.md): the Wrapper over a Forgejo forge; its
  [design](projects/fjw/design.md) and the superseded issue-verbs proposal.
- [ghw](projects/ghw/index.md): the Wrapper over GitHub, with the triage
  reference wrappers; its [design](projects/ghw/design.md) and the
  superseded triage-library-rebase proposal.
- [gitw](projects/gitw/index.md): the Wrapper over git; its
  [design](projects/gitw/design.md), the trunk-sync proposal, and the
  read-rule audit.
- [installer](projects/installer/index.md): `tooling-install`, the
  Installer that ships Source repos' tooling into Install Targets; its
  [design](projects/installer/design.md).
- [verb-grammar](projects/verb-grammar/index.md): the one grammar for
  issue Verbs that bdw, ghw, and fjw are to be built on; its
  [proposal](projects/verb-grammar/proposal.md) is the contract, its
  [design](projects/verb-grammar/design.md) covers the shared code that
  holds the Wrappers to it, and the dated paper checks record what it was
  tested against before any Wrapper was built on it.

### Tracking work

- [beads-trial](projects/beads-trial/index.md): Beads as this repo's
  Issue Tracker, kept after an in-repo trial; its
  [design](projects/beads-trial/design.md) and the dated phase-two
  proposal.
- [use-bd](projects/use-bd/index.md): the Skill that is the operating
  manual for Beads through `bdw`; its version-one proposal. Setting Beads
  up in a new repo is `setup-issue-tracker`'s, under
  [use-issues](projects/use-issues/index.md).

### Skills

- [understanding](projects/understanding/index.md): the `home-in`,
  `use-adrs`, and `use-lexicon` Skills, one project because home-in
  captures lexicon entries and ADRs through the other two; its
  [home-in design](projects/understanding/design.md).
- [handoff](projects/handoff/index.md): the Skill that writes a Handoff.
- [refine-state-doc](projects/refine-state-doc/index.md): the guide for
  writing and refining State docs.
- [know](projects/know/index.md): the Knowledge Skills, which teach
  knowledge rather than direct a procedure, under the `know-` prefix.
- [use-issues](projects/use-issues/index.md): the Issue Tracker skill
  family, shipping in slices: generic skills split by moment of need over
  self-documenting wrappers; its [design](projects/use-issues/design.md)
  covers what has shipped, and the dated proposal the rest.
- [own-the-outcome](projects/own-the-outcome/index.md): the Skill that
  runs a multi-agent job with the lead session as its directly responsible
  individual, and the four Agent definitions for its lieutenant
  roles; its [design](projects/own-the-outcome/design.md).

### Agent definitions

- [tl](projects/tl/index.md): the tech lead, a long-lived main session
  that is one project's first point of contact and coordinates its
  sub-agents and sessions; its [design](projects/tl/design.md). This
  repo runs one, `TL-agent-tooling`: `CLAUDE.md` ("Tech lead session")
  says what agents send it, and `TL.md` at the repo root holds its
  settings for this project.

## Cross-cutting audits

Dated audits that span several projects live under `audits/`; like every
dated doc, each opens with a note giving its date and pointing to current
state. Each is `final`, so it is never updated to describe later state.

- [The agent-versus-human line](audits/2026-10-11-agent-versus-human-line.md),
  as of 2026-10-11: every point where a Skill or Wrapper decides what an
  agent may do on its own and what needs a human, the principles behind
  them, and the inconsistencies awaiting the maintainer's decisions.
- [Issue guidance extraction](audits/2026-10-26-issue-guidance-extraction/index.md),
  as of 2026-10-26: every principle about how agents use Issues, quoted
  from the issue Skills, the ADRs, the lexicon, and the Issue Tracker, with
  its provenance, merged into one catalog and a requirements draft for the
  Issue Tracker skill family.

## Exit-code contract

All agent-tooling software, every Wrapper family and the Installer, exits
with one contract, so a caller (an unattended agent especially) knows what
to do next without knowing which tool ran or what it runs underneath. Each
code borrows the meaning of an HTTP status class. Why this contract, and
the alternatives rejected, is
[ADR 0013 (one exit-code contract for all agent-tooling software)](adr/0013-one-exit-code-contract-for-all-agent-tooling.md).

| Code | Means | HTTP analogue | Caller's next step |
|---|---|---|---|
| `0` | It worked: done, including a converged no-op, and a read that answered | 2xx | proceed |
| `1` | Broken on our side, not the caller's fault: a crash, configuration, the Roster, credentials, a missing binary, the network | 5xx | stop and report |
| `2` | The caller must change something on their side: the call, or the state it acts on; the JSON says which | 400, 409 | fix it; never retry unchanged |
| `3` | The named resource does not exist | 404 | treat it as an answer |
| `4` | Policy forbids this caller this action | 403 | don't, or ask a human |
| `5` | Partial completion: the caller has work to do, as the output directs, before resuming | none | act on the output, then resume |

How the boundaries fall:

- **2 is about whose fault, not when it is caught.** A malformed call is
  `2` whether the Wrapper catches it while parsing, after a local read,
  or after a network call, and whether the Wrapper or the tool beneath
  it detects it. So is a call naming the wrong kind of object: on a forge
  that numbers issues and PRs from one index space, a number naming a
  real object of the other kind is `2`, and the message names the sibling
  Verb. So is state the caller must change first: a dirty worktree, a
  remote that moved under a lease, a branch that already exists.
- **3 is non-existence only.** A number naming nothing, an unknown Roster
  label, a missing branch. A forge answers 404 for a repo the caller
  cannot see as for one that does not exist, so both are `3`.
- **4 is authorization only.** A branch-prefix mismatch, a push to the
  default branch, a merge gate, a forbidden flag such as bd's `--actor`, a
  forge grant too weak for the action (HTTP 403). Asking a human is the
  way forward; rephrasing the call is not.
- **1 covers everything inside the abstraction.** Configuration, Roster,
  and credential faults, a missing `git`, `gh`, or `bd`, network failures,
  a write that may or may not have landed, and any crash: an uncaught
  Python exception exits 1, which reads correctly. No code says "retry":
  a Wrapper retries internally where a retry is worthwhile and safe, and
  otherwise a retry is the caller's judgement.
- **5 means stopped part way, with the way to finish in the output.** A
  `gitw-rebase` conflict stop is one case: the JSON
  (`"action": "conflict"`) lists what to resolve before `continue`. A
  Verb whose writes cannot be made atomic is the other: `fjw-pr-close`
  posts its comment and then closes, and when the close fails it exits 5,
  saying that a re-run with the same comment file finishes the close
  without posting the comment again. A write that may or may not have
  landed stays 1: nothing in hand says how to finish.
- **An underlying tool's code never reaches the caller.** A Wrapper
  translates git's, gh's, or bd's failures into the contract.
- **Outside the contract:** 126 and 127 (the shell could not run the
  command) and 128 + N (signal N ended it).

The code constants live in `cli/lib/plan.py`, beside transitional names
for the earlier seven codes that unmigrated families still exit with;
the last family's migration removes them (`agent-tooling-cjvo`, the
six-code migration epic). Where a family's Verbs do not exit this way yet, its
Known gaps says so; until a family's gap clears, its Skill states the
codes it actually exits with.

## Argument contract

A Wrapper accepts exactly the arguments its usage line defines. A
surplus positional is a usage error, exit `2`, and so is a flag-shaped
token (one beginning with `-`) anywhere the usage line does not define
it.

The reason is the Permission system. A rule may put its wildcard in the
middle (`Bash(foo bar * baz)`), and that rule matches
`foo bar x baz --something-dangerous` too. Such a rule is only as tight
as the Wrapper's own grammar: a Wrapper that ignored or absorbed the
trailing token would run a command the rule's author never meant to
grant. Rejecting what the usage line does not define is therefore a
security property, not a nicety.

Two parsers keep the contract: one shared by the Verbs of the Verb
grammar, and each earlier Verb's own.

### Verbs on the Verb grammar

A Verb of the [Verb grammar](projects/verb-grammar/index.md) parses its
arguments with the one shared parser (`cli/lib/verb_arguments.py`), by the
grammar's rule
([Arguments and flags](projects/verb-grammar/proposal.md#arguments-and-flags)).
Which Wrappers have such Verbs is in the grammar's
[Status](projects/verb-grammar/index.md#status).

- **Positionals, then flags.** Every required argument is a positional,
  and every optional one is a flag, written `--name=value` as one token.
  Everything before the first token that begins with `--` is a
  positional, and everything from it on must be a flag the Verb defines.
- **No value begins with `-`.** A positional that does is refused,
  whichever slot it falls in, so a required slot never takes a
  flag-shaped token; so is a flag whose value does (`--label=--force`).
  A file whose name begins with `-` is spelled `./-name`.
- **Exact count.** The positionals number what the usage line says, and
  none is optional but the words after `help`. Where a Verb takes a list
  and then a file, the last positional is the file and the list is what
  comes before it, so a flag never ends the list early.
- **Defined flags only.** Refused: a flag the Verb does not define, a
  flag with no value, a second use of a flag that is not repeatable, a
  value outside a flag's closed set, and `--help`, which points to the
  Wrapper's `help` Verb. A flag the Wrapper's platform cannot honour is
  refused with the reason, never ignored.
- **The Verb's words first.** A flag before the words that name the Verb
  is refused, since a prefix rule starts at those words.

The parser settles shape, and holds a value only to a closed set the
grammar itself defines: a flag's choices, and a Wrapper's link types.
Each Verb validates its other values on their own terms: a closed-set
value is the [token](projects/verb-grammar/design.md#the-token-function)
of a name the repo's Tracker Schema declares, and a file is one in a
staging directory.

### Hand-parsed Verbs

The `gitw-*`, `ghw-*`, and `fjw-*` executables and `tooling-install`
each parse their own arguments, and each usage line says what flags, if
any, follow its positionals:

- **Fixed arity.** A Verb checks its argument count exactly, before it
  reads a roster, a forge, or an Install Target, so one extra token,
  flag-shaped or not, is refused.
- **Optional slots.** A flag-shaped token in an optional positional
  slot is refused at parse time, never taken as the value: a remote
  name, a target name, or a mode word.
- **Variadic tails** consume every element, and refuse a flag-shaped
  one at parse time. `gitw-commit`'s pathspecs and `ghw-issue-create`'s
  labels take no flags (a path that really begins with `-` is spelled
  `./-name`); `tooling-install`'s option tail refuses any token it does
  not parse. Any other element is validated like the rest of the tail:
  an extra `ghw-issue-create` label must exist in the repo's live label
  registry.
- **Required slots** take their token as the value and validate it on
  their own terms, flag-shaped or not. A title of `--bogus` is a title,
  and a message or body file named `--bogus` is read when, resolved
  against the working directory, it names a file in a staging directory.
  A Permission rule that leaves a required slot to a wildcard grants
  every value that slot accepts. One required slot is stricter:
  `ghw-issue-close`'s comment file refuses a flag-shaped path at parse
  time (spell such a path `./-name`).

### What pins it

The shared parser is pinned against every row of the shared Verb table,
on every Wrapper, in `cli/lib/verb_arguments_test.py`. Each hand-parsed
Verb's test file pins it with a surplus positional and an unrecognized
flag (the shared case for the `gitw-*`, `ghw-*`, and `fjw-*` Verbs lives
in `cli/ghw_test_support.py`; `tooling-install`'s cases are in
`cli/lib/install_test.py`).

`bdw` is outside the contract today: it passes its arguments to `bd`,
whose own parser owns the refusal. It comes under the contract, through
the shared parser, when the rebuild (`agent-tooling-84n3`) gives it only
Verbs of its own
([ADR 0030](adr/0030-bdw-offers-only-its-own-verbs.md), bdw offers only
its own Verbs). The `triage-*` reference wrappers have not been audited
against it.

## Path layout

agent-tooling's machine-specific files live in three places, one per kind
of file. Why three, and the layouts rejected, is
[ADR 0015 (three places for machine-specific files)](adr/0015-three-roots-for-machine-specific-files.md).

| Holds | Where | Subdivided |
|---|---|---|
| Machine Config: small files a person writes, some secret (the Roster, a token, an allowlist) | the Machine Config Directory, `${XDG_CONFIG_HOME:-~/.config}/agent-tooling/` | one subdirectory per tool |
| Machine State: what the tools record for their own later runs, safe to delete (a lock, a failure record, a log) | the Machine State Directory, `${XDG_STATE_HOME:-~/.local/state}/agent-tooling/` | one subdirectory per tool |
| installed tooling, written only by the Installer ([installer](projects/installer/index.md)) | the Install Targets: `~/.local/libexec/agent-tooling/`, `~/.claude/skills/`, `~/.claude/agents/` | one Install Target per kind of tooling |

Code that touches Machine Config or Machine State finds it through
`cli/lib/paths.py` and no other way. `config_dir(tool, environ)` and
`state_dir(tool, environ)` resolve a tool's subdirectory of the Machine
Config Directory or the Machine State Directory from the environment
mapping the caller passes; `config_root` and `state_root` return the XDG
base directory above each; and `ensure_private_dir(path, root)` creates
a directory at or below a base directory with mode 0700, creating the
base directory if it is missing but never its parent. An unset, empty,
or relative XDG variable falls back to its default under `HOME`, as the
XDG Base Directory spec directs; with no usable `HOME` either, the
resolvers return None and the caller decides whether that means skip or
fail. The module docstring has the details.

A Machine Config file written in TOML is read through
`cli/lib/toml_subset.py`, since the system Python 3.9 has no `tomllib`. It
takes the subset these files need (tables, strings without escapes,
integers, booleans, arrays of strings) and refuses a file with anything
else in it, whole: one unreadable line can put the keys after it in the
wrong table, and these files say which repo, account, or host a Wrapper
may act on. Its errors name the line and never quote the file, which may
hold a credential. What a refusal leads to, and which keys a file may
hold, are its caller's.

Staging directories (`/tmp/claude/`, a background job's `tmp/`) are
scratch space for message and body files, not machine-specific files, and
sit outside the layout (`cli/lib/staging.py`).

Code that predates the layout does not follow it yet, and each move has
its own Issue: gitw's Roster (`agent-tooling-fpkl.5`) and fjw's config
(`agent-tooling-fpkl.6`) are still read from `~/.config/gitw/` and
`~/.config/fjw/` without the helper; triage-issues' guard marker and
lock have yet to move into the Machine State Directory
(`agent-tooling-fpkl.9`); and the README's deny rules cover neither the
Machine Config Directory nor the Machine State Directory
(`agent-tooling-fpkl.7`).

## Skill descriptions

Every Skill's description sits in the Skill listing, which every session and
sub-agent pays for before it does anything, so a description carries only
what its loading route needs. Why, and the alternatives rejected, is
[ADR 0026 (a Skill's description is sized by how the Skill loads)](adr/0026-skill-descriptions-are-sized-by-how-the-skill-loads.md).

| How the Skill loads | Front matter and description | Skills |
|---|---|---|
| Only the user invokes it, and no agent or automation ever needs to | `disable-model-invocation: true`; one line | `whatd-i-miss` |
| Something else tells the agent to load it: a CLAUDE.md, a hook, an Agent definition, another Skill | what it is, and when, in a sentence or two | `use-git`, `use-github`, `use-forgejo`, `use-bd`, `own-the-outcome` |
| A clear-cut condition, with no judgement left | what it is, and an absolute trigger ("Always load before ...") | `create-issue`, `work-issue`, `breakdown-issue`, `setup-issue-tracker`, `handoff` |
| A judgement call, or model-invocable for convenience | what it is, and a terse trigger | `home-in`, `triage-issues`, `use-adrs`, `use-lexicon`, `refine-state-doc` |
| A Knowledge Skill | the distillation of its knowledge, as tight as the content allows, and a terse trigger | `know-issues`, `know-unattended` |

No description carries a list of trigger phrases or an EXCLUDE clause:
telling neighbouring Skills apart is the bodies' job.

Trigger text starts terse and grows only to fix an observed trigger miss: a
Skill that did not load where the user expected it to, or loaded where it
did not belong. Report a miss by filing an Issue labelled `area:skills` that
names the Skill, what was said or happening, and what loaded instead. The
change that broadens the description names that Issue in its `Lands:`
trailer and adds only the words the miss shows are needed.
