# TL.md: this project's settings for its tech lead

Settings for this project's tech lead session, read by the `tl` Agent
definition (`agents/tl.md`, "Project settings (`TL.md`)"). Each setting
here replaces the matching default in that definition; where this file is
silent, the default holds.

## Inbound channels

The start-up baseline checks one inbound channel for pending messages: the
Mailbox that `BRAIN.md` describes, in the one directory its "Receive" step
says to read. `BRAIN.md` is the source of truth for what the Mailbox and a
Message are, where that directory is, and how a Message is marked
consumed; a Message not yet marked consumed is pending.
