"""What surrounds every bdw Verb that runs bd.

A Verb is a function that takes the Call (lib.verb_command) and the
workspace's bd (lib.beads.bd.Bd), and returns an exit code or None:

    @on_beads
    def show(call, bd):
        plan.emit(bd.read("show", *call.values["issue"]))

on_beads makes it the handler that lib.beads.handlers declares.
"""

from __future__ import annotations

import functools
import os
import signal
from typing import Callable, Optional

from lib import verbs
from lib.beads import push_step
from lib.beads.bd import Bd, BdFailure
from lib.beads.output import say
from lib.verb_command import Call


def on_beads(verb: Callable[[Call, Bd], Optional[int]]
             ) -> Callable[[Call], Optional[int]]:
    """`verb` as a handler: open the workspace, run it, print a BdFailure
    it lets pass after `bdw:` and exit with its code, and then take the
    push step, however the Verb ended. Whether the call may write, and so
    whether bd's version stops it and whether it can owe a push, comes
    from its row in the shared table."""
    @functools.wraps(verb)
    def handler(call: Call) -> Optional[int]:
        bd = None
        try:
            bd = Bd.open(os.environ, is_read=call.verb.act == verbs.READ)
            return verb(call, bd)
        except BdFailure as failure:
            say(failure.reason)
            return failure.code
        except KeyboardInterrupt:
            say("interrupted" + ("; a write may have landed"
                                 if bd is not None and bd.push_due else ""))
            return 128 + signal.SIGINT
        finally:
            if bd is not None:
                push_step.after_call(bd.beads_dir, bd.path, bd.environment,
                                     bd.push_due)
    return handler
