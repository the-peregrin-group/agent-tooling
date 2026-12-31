# TL.md: this project's settings for its tech lead

Settings for this project's tech lead session, read by the `tl` Agent
definition (`agents/tl.md`, "Project settings (`TL.md`)"). Each setting
here replaces the matching default in that definition; where this file is
silent, the default holds.

## Inbound channels

The start-up baseline checks one inbound channel for pending messages: the
directory of this project's Mailbox that `BRAIN.md` ("Mailbox") names
under "Receive". A Message still in that directory is pending. `BRAIN.md`
is the source of truth for where the Mailbox is and how a Message is read
and marked consumed.
