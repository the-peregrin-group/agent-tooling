"""GitHub-specific library for the ghw-* wrappers.

Modules:
  handlers     -- what the one command `ghw` declares to the shared Verb
                  table: its handlers, what is not built yet, and its help
  gh           -- thin subprocess layer over the `gh` CLI (GraphQL/REST, die())
  boards       -- repo/label/board orientation, canonical-board resolution,
                  and board/item mutations
  repo_schema  -- the repo's Tracker Schema, read from TRACKER.md on its
                  default branch, with its warnings
  labels       -- the label attachment contract
  label_schema -- ghw-label-sync's desired labels, from the Tracker Schema,
                  and their diff against the live ones
  board_schema -- the board the Tracker Schema asks for: colours,
                  conformance, and option and migration plans
  pulls        -- pure PR-merge gate checks
"""
