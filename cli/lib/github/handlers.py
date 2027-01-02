"""What ghw declares to the shared Verb table (lib.verbs.declared).

  HANDLERS -- the callable for each Verb ghw has built.
  UNBUILT  -- the Issue that builds each of the others. A change that
              builds a Verb moves it from here to HANDLERS.
  HELP     -- ghw's own words on the help pages.
"""

from __future__ import annotations

from typing import Dict

from lib import verb_command, verbs

HANDLERS = {
    "help": verb_command.print_help,
}

# The Issue that builds each Verb still to come. A twin is built with its
# default Verb, so only the default is named.
_BUILT_BY = {
    "agent-tooling-fyxo.4": ("orient",),
    # fyxo.5 builds `tracker plan` and `apply` for labels; fyxo.6 then
    # extends both to the project board.
    "agent-tooling-fyxo.5": ("tracker plan", "tracker apply"),
    "agent-tooling-fyxo.7": ("tracker prune",),
    "agent-tooling-fyxo.8": ("issue show",),
    "agent-tooling-fyxo.9": ("issue list",),
    "agent-tooling-fyxo.10": ("issue search",),
    "agent-tooling-fyxo.11": ("issue create",),
    "agent-tooling-fyxo.12": ("issue comment add", "issue comment edit",
                              "issue comment delete"),
    "agent-tooling-fyxo.13": ("issue claim", "issue release", "issue move"),
    "agent-tooling-fyxo.14": ("issue close", "issue reopen"),
    "agent-tooling-fyxo.15": ("issue edit title", "issue edit body",
                              "issue edit kind", "issue edit priority",
                              "issue label add", "issue label remove"),
    "agent-tooling-fyxo.16": ("issue link add", "issue link remove",
                              "issue parent set", "issue parent clear",
                              "issue parent create"),
    "agent-tooling-fyxo.17": ("issue duplicate", "issue supersede",
                              "issue merge"),
    "agent-tooling-fyxo.18": ("issue human-input request",
                              "issue human-input clear", "issue delete"),
}


def _with_twins() -> Dict[str, str]:
    unbuilt = {name: issue for issue, names in _BUILT_BY.items()
               for name in names}
    for row in verbs.VERBS:
        if row.default in unbuilt:
            unbuilt[row.name] = unbuilt[row.default]
    return unbuilt


UNBUILT = _with_twins()

_UNTIL_BUILT = (
    "For a Verb not built yet, the separate ghw-* executables do the work\n"
    "where they can: {executables}.\n"
    "Each prints its usage with --help.")

HELP = {
    "": "ghw works on GitHub. <repo> is written owner/name, and <identity> "
        "names the\nForge identity the call acts as.\n\n"
        + _UNTIL_BUILT.format(
            executables="ghw-orient, ghw-issue-*, ghw-label-sync,\n"
                        "ghw-board-set, and ghw-board-sync")
        + "\n\nPull requests are outside these Verbs: the ghw-pr-* "
          "executables do that work.",
    "issue": _UNTIL_BUILT.format(
        executables="ghw-issue-*, and ghw-board-set for a\n"
                    "state or a priority on the project board"),
    "tracker": _UNTIL_BUILT.format(
        executables="ghw-label-sync for labels, and\n"
                    "ghw-board-sync for the project board"),
}
