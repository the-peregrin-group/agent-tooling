"""What bdw declares to the shared Verb table (lib.verbs.declared).

  HANDLERS -- the callable for each Verb bdw has built.
  UNBUILT  -- the Issue that builds each of the others. A change that
              builds a Verb moves it from here to HANDLERS.
  HELP     -- bdw's own words on the help pages.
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
    "agent-tooling-84n3.5": ("orient", "issue show"),
    "agent-tooling-84n3.6": ("issue list", "issue search"),
    "agent-tooling-84n3.7": ("issue create", "issue comment add"),
    "agent-tooling-84n3.8": ("issue claim", "issue release", "issue move"),
    "agent-tooling-84n3.9": ("issue human-input request",
                             "issue human-input clear"),
    "agent-tooling-84n3.10": ("issue edit title", "issue edit body",
                              "issue edit kind", "issue edit priority",
                              "issue label add", "issue label remove"),
    "agent-tooling-84n3.11": ("issue link add", "issue link remove",
                              "issue parent set", "issue parent clear",
                              "issue parent create"),
    "agent-tooling-84n3.12": ("issue close", "issue reopen"),
    "agent-tooling-84n3.13": ("issue duplicate", "issue supersede",
                              "issue merge", "issue delete"),
    "agent-tooling-u9n.23": ("tracker plan",),
    "agent-tooling-84n3.14": ("tracker apply", "tracker prune"),
}


def _with_twins() -> Dict[str, str]:
    unbuilt = {name: issue for issue, names in _BUILT_BY.items()
               for name in names}
    for row in verbs.VERBS:
        if row.default in unbuilt:
            unbuilt[row.name] = unbuilt[row.default]
    return unbuilt


UNBUILT = _with_twins()

_COMMENTS = ("Beads' comments can be added and never changed or removed. To "
             "correct one,\nadd a comment that corrects it.")

HELP = {
    "": "bdw runs Beads (bd) in the workspace of the current directory, and "
        "records the\nsession as the Actor of every write.\n\n"
        "Its own Verbs are still being built. Until they are, any first word "
        "but help,\norient, issue, and tracker is a bd command, which bdw "
        "passes to bd: `bdw --help`\nlists them, and `bdw help <command>` "
        "prints bd's page for one.\n\n" + _COMMENTS,
    "issue": _COMMENTS,
    "issue any": _COMMENTS,
    "issue comment": _COMMENTS,
    "issue any comment": _COMMENTS,
    "issue comment edit": _COMMENTS,
    "issue comment delete": _COMMENTS,
}
