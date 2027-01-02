"""The fjw deployment-config file: ~/.config/fjw/config.toml.

This file is the stable interface between the wrappers and the deployment
(your deployment tooling provisions and rotates the machine-account token by
rewriting it; no consumer-side change is ever needed). Calling agents never see the
token: user-level deny rules cover ~/.config/fjw/** wholesale, and no fjw
verb ever prints it.

Keys:
    api_url  -- base URL of the Forgejo instance (https://host[:port][/path]);
                a trailing /api/v1 is tolerated and normalized away
    token    -- the machine-account API token (scopes: write:repository +
                write:issue)
    ssh_host -- optional: the git-over-SSH host, which may differ from
                the API host; reserved for git-over-SSH, parsed and
                validated but read by no Verb
    ssh_port -- optional: the git-over-SSH port (reserved, unused, like
                ssh_host)

The file is flat: lib.toml_subset reads it, and a table in it is refused.

Config problems exit 1 (EXIT_BROKEN in the Exit-code contract): a missing
or malformed config is the deployment's to fix, never the caller's.
"""

from __future__ import annotations

import stat
import sys
from dataclasses import dataclass
from pathlib import Path

from lib import toml_subset

DEFAULT_PATH = Path("~/.config/fjw/config.toml")


class ConfigError(Exception):
    """Raised when the config file is missing, unreadable, or malformed."""


@dataclass(frozen=True)
class Config:
    api_url: str
    token: str
    ssh_host: str | None = None
    ssh_port: int | None = None


def load(path_for_testing: Path | None = None) -> Config:
    """Load and validate the config file.

    Raises ConfigError on a missing file, unparseable TOML, missing required
    keys, or wrongly-typed values. Warns on stderr (but proceeds) when the
    file is readable by group/other -- it should be mode 0600.

    `path_for_testing` substitutes the config path in unit tests; production
    callers must never pass it.
    """
    path = (path_for_testing or DEFAULT_PATH).expanduser()
    try:
        raw = path.read_bytes()
    except OSError as error:
        raise ConfigError(
            f"cannot read {path}: {error.strerror or error}; "
            "fjw requires the deployment config described in its header"
        )
    mode = stat.S_IMODE(path.stat().st_mode)
    if mode & 0o077:
        print(
            f"warning: {path} is mode {mode:o}; it holds a credential and "
            "should be 0600",
            file=sys.stderr,
        )
    try:
        data = toml_subset.parse(raw.decode("utf-8"))
    except (toml_subset.TOMLSubsetError, UnicodeDecodeError) as error:
        raise ConfigError(f"cannot parse {path}: {error}")
    if any(isinstance(value, dict) for value in data.values()):
        # A key below a [table] line would otherwise be dropped in silence.
        raise ConfigError(f"{path}: this config has no tables")

    api_url = data.get("api_url")
    token = data.get("token")
    if not isinstance(api_url, str) or not api_url.strip():
        raise ConfigError(f"{path}: 'api_url' must be a non-empty string")
    if not isinstance(token, str) or not token.strip():
        raise ConfigError(f"{path}: 'token' must be a non-empty string")
    if not api_url.startswith("https://"):
        raise ConfigError(
            f"{path}: 'api_url' must be https:// -- the token rides every "
            "request"
        )
    ssh_host = data.get("ssh_host")
    if ssh_host is not None and not isinstance(ssh_host, str):
        raise ConfigError(f"{path}: 'ssh_host' must be a string")
    ssh_port = data.get("ssh_port")
    if ssh_port is not None and (isinstance(ssh_port, bool) or not isinstance(ssh_port, int)):
        raise ConfigError(f"{path}: 'ssh_port' must be an integer")

    normalized = api_url.strip().rstrip("/")
    if normalized.endswith("/api/v1"):
        normalized = normalized[: -len("/api/v1")]
    return Config(
        api_url=normalized,
        token=token.strip(),
        ssh_host=ssh_host,
        ssh_port=ssh_port,
    )
