"""bdw's own lines on stderr, which never raise when stderr has gone away."""

from __future__ import annotations

import os
import sys


def drop_stderr() -> None:
    """Point file descriptor 2 at /dev/null once bdw's stderr has gone
    away (a reader that closed the pipe, say). Bytes still buffered in
    sys.stderr then flush harmlessly, so the interpreter's flush at exit
    cannot fail and replace bdw's exit code with Python's 120. This is the
    remedy the CPython docs give for a broken pipe (the signal module's
    "Note on SIGPIPE")."""
    try:
        devnull = os.open(os.devnull, os.O_WRONLY)
    except OSError:
        return
    try:
        os.dup2(devnull, sys.stderr.fileno())
    except (OSError, ValueError):
        pass
    finally:
        os.close(devnull)


def emit(text: str) -> None:
    """Write one line on stderr; never raise if stderr has gone away."""
    try:
        print(text, file=sys.stderr, flush=True)
    except OSError:
        drop_stderr()


def say(message: str) -> None:
    emit(f"bdw: {message}")
