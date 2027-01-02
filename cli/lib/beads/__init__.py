"""bdw's own Verbs, and the one place they run bd.

  handlers.py  -- what bdw declares to the shared Verb table: the callable
                  for each Verb it has built, the Issue that builds each of
                  the others, and its words on the help pages.
  runner.py    -- on_beads, which makes a Verb's function a handler: it
                  opens the workspace, prints bd's failures, and pushes.
  bd.py        -- the workspace's bd: the Actor's environment, the two
                  probes, and one bd call with its failure translated into
                  the Exit-code contract.
  push_step.py -- the push to the Dolt remote that follows a call.
  output.py    -- bdw's own lines on stderr.

cli/bdw uses the last three for its pass-through too. The design is
docs/projects/bdw/design.md.
"""
