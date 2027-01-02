"""The push step: what bdw does about the Dolt remote after a call.

Nothing here may change bdw's exit, so any exception becomes one warning
line. The push itself is lib.bdw_push, imported only when a push is to be
requested or restarted: a call that owes nothing reads only
lib.bdw_push_state, a hash and a few file checks.
"""

from __future__ import annotations

from pathlib import Path
from typing import Mapping

from lib.beads.output import say


def after_call(beads_dir: Path, bd: str, environment: Mapping[str, str],
               wrote: bool) -> None:
    """Warn while the last push failed; request a push when the call
    `wrote`; after any other call, start a worker if a push is still owed
    (a killed worker's, say) and none is running. Does nothing under
    BD_NO_PUSH (any value in lib.bdw_push_state.TRUTHY)."""
    try:
        from lib import bdw_push_state
        if bdw_push_state.is_truthy(environment.get("BD_NO_PUSH")):
            return
        state = bdw_push_state.state_dir(beads_dir, environment)
        _warn_last_push(state)
        if wrote:
            from lib import bdw_push
            problem = bdw_push.request_push(beads_dir, bd, environment)
            suffix = "this write is not pushed to the Dolt remote"
        elif state is not None and bdw_push_state.push_owed(state):
            from lib import bdw_push
            problem = bdw_push.resume_push(beads_dir, bd, environment)
            suffix = "an owed push to the Dolt remote is not restarted"
        else:
            problem = None
        if problem is not None:
            say(f"warning: {problem}; {suffix}")
    except Exception as error:  # noqa: BLE001 -- the push must never fail bdw
        say(f"warning: the push step failed: {error}")


def _warn_last_push(state: Path | None) -> None:
    from lib import bdw_push_state
    failure = (bdw_push_state.last_failure(state) if state is not None
               else None)
    if failure is None:
        return
    say(f"warning: the last push of this Beads database to its Dolt remote "
        f"failed ({failure.get('time', '?')}: "
        f"{failure.get('reason', 'unknown')}); "
        f"details in {state / 'push.log'}")
