# tl: design

The living design of the `tl` Agent definition. What ships and where is in
the [index](index.md).

## Pinning is the user's act

The tech lead asks the user to pin a session and never pins one itself,
because an agent has no supported way to pin. Pinning is done only in
agent view (the `agents:togglePin` keybinding, `Ctrl+T` by default;
[agent view](https://code.claude.com/docs/en/agent-view)). No CLI flag,
setting, or environment variable does it, as checked on Claude Code
2.1.332 on 2026-11-29. The pin state the harness keeps under
`~/.claude/jobs/` is undocumented, so the definition forbids writing it.

If a later Claude Code release adds a supported way to pin, the tech lead
can pin its own sessions and the definition's "ask the user" rule goes.
