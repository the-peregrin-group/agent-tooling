# tl: the tech lead Agent definition

## Overview

The `tl` Agent definition makes a session the tech lead of one project: a
long-lived main session, started with `claude --agent tl` and named
`TL-<project-name>`, that is the first point of contact for the user and
for other agents, both those working in the project and those coordinating
from other projects. It is never spawned as a sub-agent.

The tech lead keeps its context for judgement. It delegates every work
product to sub-agents and to independent sessions that it starts and
retires, and does only targeted orientation and small coordination acts
itself. It routes the Handoffs it receives, telling an authorized
continuation of tracked work from a request that the user must decide on;
merges ready pull requests into an Agent integration branch where the
project has one; and brings the user only the decisions that are the
user's.

Project state stays in the project: its Issue Tracker, where it has one,
and its docs. The tech lead keeps one private coordination file for what
is in flight and recorded nowhere else yet.

The definition assumes a git project. Its Issue Tracker rules apply only
where the project has an Issue Tracker, and defer to the `know-issues`
Skill and the tracker platform's Skills. A project may replace the
definition's defaults in a `TL.md` at its root. It is separate from the
[own-the-outcome](../own-the-outcome/index.md) Skill and does not use it.

## Status

| Capability | State | Where |
|---|---|---|
| A long-lived main-session tech lead for one project, on the top tier's model, with web and notebook tools denied | shipped | `agents/tl.md` |
| Start-up: a check for a second session of the same name, the coordination file, and one capped read-only baseline of the project | shipped | `agents/tl.md` |
| Routing of research, work the user need not attend, independent review, work that needs the user, cross-project questions, and landing | shipped | `agents/tl.md` |
| Project settings in an optional `TL.md` at the project's root, which replace the definition's defaults: which decisions are the user's, where the coordination file lives, which inbound channels the baseline checks | shipped | `agents/tl.md` |
| Resuming after a compaction or a respawn from the coordination file on disk, without repeating the start-up baseline | shipped | `agents/tl.md` |
| Three kinds of independent session (single-issue, point-of-contact, human-facing), each with naming, pinning, and retirement rules | shipped | `agents/tl.md` |
| Sessions and the tech lead message each other by session name, one line that points to the issue or pull request | shipped | `agents/tl.md` |
| Point-of-contact sessions start as Unattended sessions and human-facing ones as Attended sessions; single-issue sessions are attended unless the user has said they are away | shipped | `agents/tl.md` |
| Handoffs received are classified by where the sender runs, and routed as an authorized continuation, a deferred continuation, or a request the user decides on | shipped | `agents/tl.md` |
| One private coordination file for in-flight coordination, written only by the tech lead, rewritten in place, stamped with its writer, and capped in length | shipped | `agents/tl.md` |
| A default list of the decisions that are the user's, each brought to the user one at a time; the tech lead decides everything else without waiting, as a stated assumption listed for the user's review | shipped | `agents/tl.md` |
| Friction with the definition is reported to the `TL-agent-tooling` session | shipped | `agents/tl.md` |

### Known gaps

- Inbound channels are checked only in the start-up baseline, so a message
  that arrives later can go unseen until the next fresh start, and the
  definition does not say what the tech lead does with a pending message
  (agent-tooling-nrqf).
