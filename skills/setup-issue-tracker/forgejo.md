# Setting up Forgejo issues

The Forgejo mechanics of `setup-issue-tracker`, read when its plan reaches
a step on Forgejo. `fjw` has no issue or label Verbs yet, so most of a
Forgejo setup cannot go through a Wrapper today: say so in the plan, and
leave what needs those Verbs for the owner to do by hand or to wait.

## Forge identity, today

fjw acts as one machine account, the identity in its Machine Config
(`~/.config/fjw/config.toml`, which `use-forgejo` describes). The owner writes
that file; an agent never reads or edits it. There is no Verb that
registers a second identity or a per-repo one.

Giving the machine account access is the owner's act in the forge's own
settings: add the account to the repo as a collaborator. Read access is
the recommended grant for pull requests (it can open, comment on, and
close its own, and cannot merge). Whether that grant is enough to file,
edit, and label issues is not verified yet; until it is, the plan says
which access it proposes and why.

## Where state and priority are recorded

Forgejo has no status field beyond open and closed, so an open Issue State
is recorded as one label on the Issue, as the Tracker Schema says. That
label is fjw's: it creates the state labels from what the copy already
declares and sets them itself, so the owner designates nothing for it in
the copy and nobody creates a state label by hand. fjw does not do this
yet, and until it does a Forgejo repo records no state beyond open and
closed: say so in the plan. The label that records a Close Reason is fjw's
in the same way and not built yet either. Kind and priority are carried
by labels too, as the Tracker Schema says; until fjw has the Verbs that
create and set them, the owner creates those labels by hand, each named
for its kind or priority.
