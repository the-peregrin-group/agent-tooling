"""The workspace's bd: how bdw finds it, checks it, and runs it.

  find_bd()           -- the real bd on PATH.
  child_environment() -- the environment bd runs in: the session's Actor.
  check_workspace()   -- the two probes that come before any other call.
  Bd                  -- bd as a Verb runs it: JSON in, and a failure
                         raised as a BdFailure that carries its exit code.

cli/bdw's pass-through uses the first three and runs bd itself, since
there bd's own output reaches the caller. A Verb uses Bd, which it is
given by lib.beads.runner; bd's output never reaches its caller.

What bd prints was observed on the versions in VERIFIED_BD_VERSIONS.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import signal
import subprocess
from pathlib import Path
from typing import List, Mapping, Optional, Sequence, Tuple

from lib import plan
from lib.actor import derive_actor, session_id
from lib.beads.output import say

# The bd versions bdw, the use-bd Skill, and its quirks.md were verified
# against.
VERIFIED_BD_VERSIONS = ("1.3.0",)

_PROBE_TIMEOUT = 60

# The bdw command that ships beside lib/, which a `bd` on PATH must not be.
_BDW = Path(__file__).resolve().parents[2] / "bdw"


class BdFailure(Exception):
    """A call that ends here: `reason` is the line to print after `bdw:`,
    and `code` the exit under the Exit-code contract."""

    def __init__(self, code: int, reason: str) -> None:
        super().__init__(reason)
        self.code = code
        self.reason = reason


# ---------------------------------------------------------------------------
# Before bd runs
# ---------------------------------------------------------------------------

def find_bd() -> str | None:
    """The real bd on PATH, or None -- including when PATH's `bd` is bdw
    (a defensive guard against a future rename that would otherwise run
    itself forever)."""
    found = shutil.which("bd")
    if found is None:
        return None
    if os.path.realpath(found) == os.path.realpath(_BDW):
        return None
    return found


def child_environment(environ: Mapping[str, str]) -> dict:
    """`environ` with the session's Actor in BD_ACTOR and BEADS_ACTOR, and
    its session ID in CLAUDE_SESSION_ID, or no CLAUDE_SESSION_ID when it
    has none. All three override whatever the caller supplied."""
    environment = dict(environ)
    actor = derive_actor(environ)
    environment["BD_ACTOR"] = actor
    environment["BEADS_ACTOR"] = actor
    session = session_id(environ)
    if session is None:
        environment.pop("CLAUDE_SESSION_ID", None)
    else:
        environment["CLAUDE_SESSION_ID"] = session
    return environment


def check_workspace(bd: str, environment: Mapping[str, str],
                    is_read: bool) -> Path:
    """Probe the workspace and bd's version; return the Beads directory.

    Raises BdFailure when there is no workspace config, and for a write on
    a bd version outside VERIFIED_BD_VERSIONS. A read on such a version
    only prints a warning. Raises OSError or subprocess.SubprocessError
    when bd cannot be run.
    """
    beads_dir = _beads_dir(bd, environment)
    version = _bd_version(bd, environment)
    if version not in VERIFIED_BD_VERSIONS:
        unverified = (f"bd version {version or 'unknown'} is not verified "
                      f"(verified: {', '.join(VERIFIED_BD_VERSIONS)})")
        if not is_read:
            raise BdFailure(plan.EXIT_BROKEN,
                            f"refusing a write: {unverified}")
        say(f"warning: {unverified}; reading anyway")
    return beads_dir


def _probe(bd: str, arguments: Sequence[str],
           environment: Mapping[str, str]) -> tuple[int, object]:
    """Run `bd <arguments> --json`; return its exit code and its parsed
    JSON output (None when it is not JSON)."""
    result = subprocess.run(
        [bd, *arguments, "--json"],
        env=dict(environment),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=_PROBE_TIMEOUT,
    )
    return result.returncode, _parsed(result.stdout)


def _beads_dir(bd: str, environment: Mapping[str, str]) -> Path:
    code, payload = _probe(bd, ["where"], environment)
    path = payload.get("path") if isinstance(payload, dict) else None
    if code == 0 and isinstance(path, str) and path:
        if (Path(path) / "metadata.json").is_file():
            return Path(path)
        raise BdFailure(plan.EXIT_BROKEN, (
            f"refusing to run: {path} has no metadata.json, so bd would "
            "fall back to an empty database; restore the tracked .beads/ "
            "files"))
    detail = ""
    if isinstance(payload, dict) and isinstance(payload.get("message"), str):
        detail = f" (bd: {payload['message']})"
    raise BdFailure(plan.EXIT_BROKEN, (
        f"refusing to run: no Beads workspace config found from here{detail}"))


def _bd_version(bd: str, environment: Mapping[str, str]) -> str | None:
    code, payload = _probe(bd, ["version"], environment)
    if code != 0 or not isinstance(payload, dict):
        return None
    version = payload.get("version")
    return version if isinstance(version, str) and version else None


# ---------------------------------------------------------------------------
# bd as a Verb runs it
# ---------------------------------------------------------------------------

class Bd:
    """bd in one workspace, for one Verb.

    read() and write() each run one bd command with `--json` and return
    what it printed, parsed. Both raise BdFailure when bd fails: exit 3
    for an Issue ID that names nothing, 2 for one that names several
    Issues, and 1, with bd's reason, for anything else. bd's stderr is
    read for that and never shown, hints and housekeeping lines included.

    actor -- the Actor ID bd records for this session.
    push_due -- whether a write has landed, or may have.
    """

    def __init__(self, path: str, environment: Mapping[str, str],
                 beads_dir: Path, is_read: bool) -> None:
        self.path = path
        self.environment = environment
        self.beads_dir = beads_dir
        self.is_read = is_read
        self.actor = environment["BD_ACTOR"]
        self.push_due = False

    @classmethod
    def open(cls, environ: Mapping[str, str], is_read: bool) -> Bd:
        """The workspace's bd, both probes passed, or BdFailure."""
        path = find_bd()
        if path is None:
            raise BdFailure(plan.EXIT_BROKEN, "bd not found on PATH")
        environment = child_environment(environ)
        try:
            beads_dir = check_workspace(path, environment, is_read)
        except (OSError, subprocess.SubprocessError) as error:
            raise _cannot_run(path, error) from error
        return cls(path, environment, beads_dir, is_read)

    def read(self, *arguments: str) -> object:
        """What `bd <arguments> --json` answers. Output that is not JSON
        is a failure, exit 1."""
        payload = self._run(arguments, writes=False)
        if payload is None:
            raise BdFailure(plan.EXIT_BROKEN, (
                f"bd {arguments[0]} answered with something that is not JSON"))
        return payload

    def write(self, *arguments: str) -> object:
        """Run a bd command that writes, and return what it answers, or
        None where that is not JSON: the write has landed either way."""
        if self.is_read:
            raise RuntimeError(f"bd {arguments[0]} writes, and the Verb's "
                               f"row in the shared table says it reads")
        return self._run(arguments, writes=True)

    def _run(self, arguments: Sequence[str], writes: bool) -> object:
        try:
            # No timeout: a write cut short may or may not have landed.
            result = subprocess.run(
                [self.path, *arguments, "--json"],
                env=dict(self.environment),
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
        except OSError as error:
            raise _cannot_run(self.path, error) from error
        code = result.returncode
        if writes and code <= 0:  # below 0, a signal ended bd
            self.push_due = True
        if code < 0:
            raise BdFailure(plan.EXIT_BROKEN, (
                f"bd {arguments[0]} was ended by {_signal_name(-code)}"
                + ("; its write may have landed" if writes else "")))
        payload = _parsed(result.stdout)
        failure = _failure(arguments[0], code, payload,
                           result.stderr.decode("utf-8", "replace"))
        if failure is not None:
            raise failure
        return payload


def _cannot_run(path: str, error: Exception) -> BdFailure:
    return BdFailure(plan.EXIT_BROKEN, f"cannot run {path}: {error}")


def _parsed(stdout: bytes) -> object:
    try:
        return json.loads(stdout.decode("utf-8", "replace"))
    except ValueError:
        return None


# ---------------------------------------------------------------------------
# bd's failures
# ---------------------------------------------------------------------------

# A command that takes several IDs (`bd show`) says this of each on stderr,
# and exits 0 when it found any of them.
_NOT_FOUND = re.compile(r"Issue (\S+) not found")
_NOT_FETCHED = re.compile(r"Error fetching \S+: .+")
# Every other command fails with one of these, after a few words of its own.
_NO_MATCH = re.compile(r'(?:.*: )?no issue found matching "([^"]*)"')
_AMBIGUOUS = re.compile(
    r'(?:.*: )?ambiguous issue ID: "([^"]*)" matches (\d+) issues\b.*')
# What bd adds for a person at a terminal. Each names a raw bd command.
_ADVICE = ("Hint:", "Run 'bd ")


def _failure(command: str, code: int, payload: object,
             stderr: str) -> Optional[BdFailure]:
    """What a bd call that exited `code` failed with, or None when it did
    what it was asked. An exit of 0 is not enough: see _NOT_FOUND."""
    lines = [line.strip() for line in stderr.splitlines()]
    lines = [line for line in lines if line and not line.startswith(_ADVICE)]
    told = [line for line in lines
            if _NOT_FOUND.fullmatch(line) or _NOT_FETCHED.fullmatch(line)]
    if code == 0 and not told:
        return None
    if not told:
        told = _reason(payload, lines)
    several, missing = _unresolved(told)
    if several:
        return BdFailure(plan.EXIT_CALLER_ERROR, "; ".join(several))
    if missing:
        return BdFailure(plan.EXIT_NOT_FOUND, "; ".join(missing))
    if told:
        return BdFailure(plan.EXIT_BROKEN, "; ".join(told))
    return BdFailure(plan.EXIT_BROKEN,
                     f"bd {command} exited {code} and gave no reason")


def _reason(payload: object, lines: Sequence[str]) -> List[str]:
    """bd's own reason: its `Error:` line and what follows it, else the
    error in its JSON, else whatever it printed on stderr."""
    for position, line in enumerate(lines):
        if line.startswith("Error:"):
            return [line[len("Error:"):].strip(), *lines[position + 1:]]
    if isinstance(payload, dict):
        # `message` is the sentence where there is one; `error` is then a
        # code.
        for key in ("message", "error"):
            text = payload.get(key)
            if isinstance(text, str) and text.strip():
                return [text.strip()]
    return list(lines)


def _unresolved(told: Sequence[str]) -> Tuple[List[str], List[str]]:
    """What bd said of the IDs it could not resolve: the ones that name
    several Issues, and the ones that name none."""
    several, missing = [], []
    for line in told:
        ambiguous = _AMBIGUOUS.fullmatch(line)
        absent = _NOT_FOUND.fullmatch(line) or _NO_MATCH.fullmatch(line)
        if ambiguous:
            several.append(f"{ambiguous.group(1)!r} is part of the IDs of "
                           f"{ambiguous.group(2)} Issues: give the whole ID")
        elif absent:
            missing.append(f"no Issue has the ID {absent.group(1)!r}")
    return several, missing


def _signal_name(number: int) -> str:
    try:
        return signal.Signals(number).name
    except ValueError:
        return f"signal {number}"
