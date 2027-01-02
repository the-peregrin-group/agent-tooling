"""Unit tests for lib.beads: a Verb run on the workspace's bd.

Each test gives bdw one Verb of its own in place of its declared ones and
runs it through lib.verb_command, in this process, against a fake `bd`
shell script and a fake workspace in a temporary directory. The fake logs
every call, answers the two probes, and otherwise prints what the test put
in the files `out` and `err` and exits with what is in `code`.

What the fake prints for an ID that names nothing, or several Issues, was
taken from bd 1.3.0 on 2027-01-02.

Run from the cli/ directory:
    python3 -m unittest discover -s . -p '*_test.py'
"""

from __future__ import annotations

import contextlib
import dataclasses
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

if __package__ in (None, ""):  # direct: python3 lib/beads/runner_test.py
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from lib import bdw_push, verb_command, verbs
from lib.beads import bd as bd_module
from lib.beads.runner import on_beads

_SKILL_LINE = "Agents, load /use-bd immediately.\n"
_SESSION = "ae218998-349e-47c7-a5c8-8073c15ef975"

_FAKE_BD = """#!/bin/sh
here=$(/usr/bin/dirname "$0")
printf '%s\\n' "$*" >> "$here/log"
case "$1" in
where)
    if [ -e "$here/no-workspace" ]; then
        printf '%s\\n' '{"error": "no_beads_directory", "message": "No workspace."}'
        exit 1
    fi
    printf '{"path": "%s"}\\n' "$here/.beads"; exit 0;;
version)
    printf '{"version": "%s"}\\n' "$(/bin/cat "$here/version")"; exit 0;;
esac
printf '%s\\n' "$BD_ACTOR" "$BEADS_ACTOR" "${CLAUDE_SESSION_ID-unset}" > "$here/identity"
/bin/cat > "$here/stdin"
/bin/cat "$here/out"
/bin/cat "$here/err" >&2
if [ -e "$here/signal" ]; then kill -KILL $$; fi
exit "$(/bin/cat "$here/code")"
"""

_NOT_FOUND_ERR = """\
Issue x-9 not found
Hint: this ID may have never existed, or may reference a deleted/purged \
record with no trace left in the live database — try 'bd history x-9'
"""
_NO_IDS_OUT = json.dumps({
    "error": "no issues found matching the provided IDs",
    "hint": "some IDs may reference deleted/purged records — try 'bd "
            "history <id>' to check",
    "schema_version": 1})


@on_beads
def _show(call, bd):
    print(json.dumps(bd.read("show", *call.values["issue"])))


@on_beads
def _claim(call, bd):
    bd.write("update", call.values["issue"], "--claim")


class OnBeadsTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, temp, ignore_errors=True)
        self.root = Path(temp).resolve()
        (self.root / ".beads").mkdir()
        (self.root / ".beads" / "metadata.json").write_text("{}")
        fake = self.root / "bd"
        fake.write_text(_FAKE_BD)
        fake.chmod(0o755)
        self.set_version("1.3.0")
        self.answer("{}")
        # No push worker is started: what is asked of the push is recorded.
        self.pushes = []
        for name in ("request_push", "resume_push"):
            patch = mock.patch.object(
                bdw_push, name,
                lambda *_, name=name: self.pushes.append(name))
            patch.start()
            self.addCleanup(patch.stop)

    def set_version(self, version: str) -> None:
        (self.root / "version").write_text(version)

    def answer(self, out: str = "", err: str = "", code: int = 0) -> None:
        for name, text in (("out", out), ("err", err), ("code", str(code))):
            (self.root / name).write_text(text, encoding="utf-8")

    def calls(self) -> list:
        return (self.root / "log").read_text().splitlines()

    def run_verb(self, handler, *argv: str, **environment: str) -> tuple:
        """(exit code, stdout, stderr) of `bdw <argv>`, its Verb run by
        `handler`."""
        name = " ".join(argv[:2])
        module = types.ModuleType("lib.fake_bdw_verbs")
        module.HANDLERS = {name: handler}
        entry = dataclasses.replace(verbs.WRAPPERS["bdw"],
                                    handlers=module.__name__)
        environ = {"PATH": str(self.root), "USER": "dan",
                   "XDG_STATE_HOME": str(self.root / "state"), **environment}
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.dict(sys.modules, {module.__name__: module}), \
                mock.patch.dict(verbs.WRAPPERS, {"bdw": entry}), \
                mock.patch.dict(os.environ, environ, clear=True), \
                contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(err):
            code = verb_command.run("bdw", list(argv))
        return code, out.getvalue(), err.getvalue()

    def show(self, *issues: str, **environment: str) -> tuple:
        return self.run_verb(_show, "issue", "show", *(issues or ("x-1",)),
                             **environment)

    def claim(self, **environment: str) -> tuple:
        return self.run_verb(_claim, "issue", "claim", "in-progress", "x-1",
                             **environment)

    # A call that works.

    def test_a_read_returns_bds_json_and_shows_none_of_its_stderr(self):
        self.answer('[{"id": "x-1"}]', err="Tip: try 'bd ready'\nnoise\n")
        self.assertEqual(self.show(), (0, '[{"id": "x-1"}]\n', ""))
        self.assertEqual(self.calls(), ["where --json", "version --json",
                                        "show x-1 --json"])
        self.assertEqual(self.pushes, [])

    def test_the_actor_is_set_over_what_the_caller_supplied(self):
        impostor = dict.fromkeys(
            ("BD_ACTOR", "BEADS_ACTOR", "CLAUDE_SESSION_ID"), "impostor")
        for environment, actor, session in (
            ({"CLAUDE_CODE_SESSION_ID": _SESSION},
             "claude-session-" + _SESSION, _SESSION),
            ({"CLAUDE_CODE_SESSION_ID": _SESSION,
              "CLAUDE_JOB_DIR": "/x/jobs/ae218998"},
             "claude-job-" + _SESSION, _SESSION),
            ({}, "attended-dan", "unset"),
        ):
            with self.subTest(actor=actor):
                self.assertEqual(self.show(**impostor, **environment)[0], 0)
                self.assertEqual(
                    (self.root / "identity").read_text().splitlines(),
                    [actor, actor, session])

    def test_bd_is_given_no_input(self):
        self.show()
        self.assertEqual((self.root / "stdin").read_text(), "")

    # bd's failures.

    def assert_fails(self, result: tuple, code: int, reason: str) -> None:
        self.assertEqual(result, (code, "", f"bdw: {reason}\n{_SKILL_LINE}"))

    def test_a_failure_exits_1_with_bds_reason_and_no_hint(self):
        for out, err, reason in (
            ("", 'Error: invalid status "nope"\nHint: see \'bd statuses\'\n',
             'invalid status "nope"'),
            ('{"error": "invalid query", "hint": "try \'bd query\'"}', "",
             "invalid query"),
            ('{"error": "some_code", "message": "A sentence."}', "",
             "A sentence."),
            (json.dumps({"error": "cannot close\nHint: try 'bd gate'"}), "",
             "cannot close"),
            ('{"error": "the reason"}', "housekeeping\n", "the reason"),
            ("", "housekeeping\nError: locked\n  by another process\n",
             "locked; by another process"),
            ("", "database is locked\n", "database is locked"),
            ("", "Error: unknown flag: --x\nRun 'bd --help' for usage.\n",
             "unknown flag: --x"),
            ("", "", "bd show exited 7 and gave no reason"),
        ):
            with self.subTest(out=out, err=err):
                self.answer(out, err, 7)
                self.assert_fails(self.show(), 1, reason)

    def test_an_id_that_names_nothing_exits_3(self):
        resolving = 'resolving x-9: no issue found matching "x-9"'
        for out, err, code in (
            (_NO_IDS_OUT, _NOT_FOUND_ERR, 1),
            # `bd show` exits 0 when it found any of the IDs it was given.
            ('[{"id": "x-1"}]', _NOT_FOUND_ERR, 0),
            (json.dumps({"error": resolving}), "", 1),
            ("", f"Error: {resolving}\n", 1),
        ):
            with self.subTest(out=out, err=err):
                self.answer(out, err, code)
                self.assert_fails(self.show("x-1", "x-9"), 3,
                                  "no Issue has the ID 'x-9'")

    def test_an_id_left_out_of_an_answer_fails_the_call(self):
        # `bd dep list` of several IDs exits 0 and warns of the ones it
        # skipped; an ID can hold a space.
        for err, code, reason in (
            ('warning: resolving x-9: no issue found matching "x-9" '
             '(skipped)\n', 3, "no Issue has the ID 'x-9'"),
            ('warning: resolving x: ambiguous issue ID: "x" matches 2 '
             'issues: [x-1 x-2] (skipped)\n', 2,
             "'x' is part of the IDs of 2 Issues: give the whole ID"),
            ("warning: no issue found: x-9 (skipped)\n", 3,
             "no Issue has the ID 'x-9'"),
            ("warning: resolving x-1: locked (skipped)\n", 1,
             "resolving x-1: locked"),
            ("Issue a b not found\n", 3, "no Issue has the ID 'a b'"),
            ("Error reading links\n", 1, "Error reading links"),
        ):
            with self.subTest(err=err):
                self.answer("[]", err, 0)
                self.assert_fails(self.show(), code, reason)

    def test_of_several_failures_the_gravest_decides_and_all_are_told(self):
        missing = "Issue x-9 not found\n"
        part = ('Error fetching x: ambiguous issue ID: "x" matches 2 issues: '
                '[x-1 x-2]\n')
        broken = "Error fetching x-1: database is locked\n"
        no_such = "no Issue has the ID 'x-9'"
        whole = "'x' is part of the IDs of 2 Issues: give the whole ID"
        for err, code, reason in (
            (missing + part, 2, f"{no_such}; {whole}"),
            (missing + broken, 1, f"{no_such}; {broken.strip()}"),
            (part + missing + broken, 1,
             f"{whole}; {no_such}; {broken.strip()}"),
        ):
            for exit_code in (0, 1):
                with self.subTest(err=err, exit_code=exit_code):
                    self.answer(_NO_IDS_OUT, err, exit_code)
                    self.assert_fails(self.show(), code, reason)

    def test_a_line_after_the_reason_is_told_and_does_not_decide(self):
        missing = 'Error: resolving x-9: no issue found matching "x-9"\n'
        no_such = "no Issue has the ID 'x-9'"
        for err, code, reason in (
            (missing + "housekeeping\n", 3, f"{no_such}; housekeeping"),
            ('Error: ambiguous issue ID: "x" matches 2 issues: [x-1 x-2]\n'
             "Use more characters\n", 2,
             "'x' is part of the IDs of 2 Issues: give the whole ID; "
             "Use more characters"),
            (missing + "Error: locked\n", 1, f"{no_such}; Error: locked"),
            ("Issue x-9 not found\nError: locked\n", 1,
             f"{no_such}; Error: locked"),
        ):
            with self.subTest(err=err):
                self.answer("", err, 1)
                self.assert_fails(self.show(), code, reason)

    def test_a_warning_about_something_else_does_not_fail_a_call(self):
        self.answer("[]", "warning: backup to remote failed (skipped)\n")
        self.assertEqual(self.show(), (0, "[]\n", ""))

    def test_words_around_an_id_do_not_make_it_missing(self):
        for reason in (
            'cannot close: the text "no issue found matching "x"" is in it',
            "could not say: Issue x-9 not found in the cache",
        ):
            with self.subTest(reason=reason):
                self.answer("", f"Error: {reason}\n", 1)
                self.assert_fails(self.show(), 1, reason)

    def test_every_missing_id_is_named(self):
        self.answer(_NO_IDS_OUT, "Issue x-8 not found\nIssue x-9 not found\n",
                    1)
        self.assert_fails(
            self.show("x-8", "x-9"), 3,
            "no Issue has the ID 'x-8'; no Issue has the ID 'x-9'")

    def test_part_of_several_ids_exits_2_and_not_3(self):
        # bd's JSON says of this, too, that it found no such Issue.
        ambiguous = 'ambiguous issue ID: "x" matches 2 issues: [x-1 x-2]'
        for out, err, code in (
            (_NO_IDS_OUT, f"Error fetching x: {ambiguous}\n"
                          "Use more characters to disambiguate\n", 1),
            ('[{"id": "y-1"}]', f"Error fetching x: {ambiguous}\n", 0),
            (json.dumps({"error": f"resolving x: {ambiguous}"}), "", 1),
        ):
            with self.subTest(out=out, err=err):
                self.answer(out, err, code)
                self.assert_fails(
                    self.show("x"), 2,
                    "'x' is part of the IDs of 2 Issues: give the whole ID")

    def test_an_issue_bd_could_not_fetch_is_not_called_missing(self):
        for out, code in ((_NO_IDS_OUT, 1), ('[{"id": "y-1"}]', 0)):
            with self.subTest(code=code):
                self.answer(out, "Error fetching x-1: database is locked\n",
                            code)
                self.assert_fails(
                    self.show(), 1,
                    "Error fetching x-1: database is locked")

    def test_an_issues_own_text_is_never_read_as_a_failure(self):
        text = json.dumps([{"title": "Issue x-9 not found"}])
        self.answer(text)
        self.assertEqual(self.show(), (0, text + "\n", ""))

    def test_an_answer_that_is_not_json_fails_a_read(self):
        self.answer("not json")
        self.assert_fails(self.show(), 1,
                          "bd show answered with something that is not JSON")

    def test_a_json_null_is_an_answer(self):
        self.answer("null")
        self.assertEqual(self.show(), (0, "null\n", ""))

    def test_an_interrupt_waits_for_bd_and_stops_the_verb(self):
        # The terminal interrupts bd too; this bd finishes all the same.
        real, waits = subprocess.Popen.wait, []

        def wait(child, timeout=None):
            waits.append(child)
            if len(waits) == 1:
                raise KeyboardInterrupt
            return real(child, timeout)

        @on_beads
        def write_twice(call, bd):
            waits.clear()
            with mock.patch.object(subprocess.Popen, "wait", wait):
                bd.write("update", "x-1")
            bd.write("close", "x-1")

        @on_beads
        def read(call, bd):
            waits.clear()
            with mock.patch.object(subprocess.Popen, "wait", wait):
                bd.read("show", "x-1")

        self.assertEqual(
            self.run_verb(write_twice, "issue", "claim", "open", "x-1"),
            (130, "", "bdw: interrupted; a write may have landed\n"
             + _SKILL_LINE))
        self.assertEqual(len(waits), 2)
        self.assertEqual(self.calls()[-1], "update x-1 --json")
        self.assertEqual(self.pushes, ["request_push"])
        self.pushes.clear()
        self.assertEqual(self.run_verb(read, "issue", "show", "x-1"),
                         (130, "", "bdw: interrupted\n" + _SKILL_LINE))
        self.assertEqual(self.pushes, [])

    def test_a_failure_says_whether_a_write_may_have_landed(self):
        found = []

        @on_beads
        def verb(call, bd):
            for run in (bd.read, bd.write):
                try:
                    run("update", "x-1")
                except bd_module.BdFailure as failure:
                    found.append(failure.may_have_landed)
        for err, code, expected in (
            ("Error: refused\n", 1, [False, False]),
            ("Issue x-1 not found\n", 0, [False, True]),
        ):
            found.clear()
            self.answer("", err, code)
            self.run_verb(verb, "issue", "claim", "open", "x-1")
            self.assertEqual(found, expected)
        found.clear()
        (self.root / "signal").touch()
        self.run_verb(verb, "issue", "claim", "open", "x-1")
        self.assertEqual(found, [False, True])

    def test_a_write_that_exits_0_beside_an_error_line_has_landed(self):
        self.answer("{}", "Error: could not refresh a cache\n", 0)
        self.assertEqual(self.claim(), (0, "", ""))

    def test_a_bd_ended_by_a_signal(self):
        (self.root / "signal").touch()
        self.assert_fails(self.show(), 1, "bd show was ended by SIGKILL")
        self.assertEqual(self.pushes, [])
        self.assert_fails(
            self.claim(), 1,
            "bd update was ended by SIGKILL; its write may have landed")
        self.assertEqual(self.pushes, ["request_push"])

    def test_a_verb_can_catch_a_failure_and_carry_on(self):
        @on_beads
        def verb(call, bd):
            try:
                bd.read("show", "x-9")
            except bd_module.BdFailure as failure:
                print(failure.code, failure.reason)
        self.answer(_NO_IDS_OUT, _NOT_FOUND_ERR, 1)
        self.assertEqual(self.run_verb(verb, "issue", "show", "x-9"),
                         (0, "3 no Issue has the ID 'x-9'\n", ""))

    # Before bd runs.

    def test_no_bd_no_workspace_and_a_bd_that_cannot_start(self):
        (self.root / "no-workspace").touch()
        self.assert_fails(
            self.show(), 1, "refusing to run: no Beads workspace config "
                            "found from here (bd: No workspace.)")
        fake = self.root / "bd"
        fake.write_text("#!/nonexistent/interp\n")
        code, _, err = self.show()
        self.assertEqual(code, 1)
        self.assertIn(f"bdw: cannot run {fake}: ", err)
        fake.unlink()
        self.assert_fails(self.show(), 1, "bd not found on PATH")

    def test_a_bd_that_cannot_start_after_the_probes(self):
        @on_beads
        def verb(call, bd):
            (self.root / "bd").unlink()
            bd.read("show", "x-1")
        code, _, err = self.run_verb(verb, "issue", "show", "x-1")
        self.assertEqual(code, 1)
        self.assertIn(f"bdw: cannot run {self.root / 'bd'}: ", err)

    def test_a_bd_that_is_bdw_itself_is_treated_as_absent(self):
        (self.root / "bd").unlink()
        bdw = Path(__file__).resolve().parents[2] / "bdw"
        self.assertTrue(bdw.is_file())
        (self.root / "bd").symlink_to(bdw)
        self.assert_fails(self.show(), 1, "bd not found on PATH")

    def test_an_unverified_bd_reads_with_a_warning_and_never_writes(self):
        self.set_version("1.4.0")
        unverified = "bd version 1.4.0 is not verified (verified: 1.3.0)"
        self.assertEqual(
            self.show(),
            (0, "{}\n", f"bdw: warning: {unverified}; reading anyway\n"))
        self.assert_fails(self.claim(), 1, f"refusing a write: {unverified}")
        self.assertNotIn("update x-1 --claim --json", self.calls())

    # Writes and the push step.

    def test_a_write_that_lands_asks_for_a_push(self):
        # What a write prints need not be JSON: it has landed either way.
        for out in ("{}", "done"):
            with self.subTest(out=out):
                self.pushes.clear()
                self.answer(out)
                self.assertEqual(self.claim(), (0, "", ""))
                self.assertEqual(self.pushes, ["request_push"])

    def test_every_kind_of_act_but_a_read_may_write(self):
        @on_beads
        def verb(call, bd):
            bd.write("update", "x-1")
        for argv in (("issue", "delete", "x-1"), ("tracker", "apply"),
                     ("issue", "create", "bug", "p1", "open", "/tmp/claude/x")):
            with self.subTest(argv=argv):
                self.pushes.clear()
                self.assertEqual(self.run_verb(verb, *argv)[0], 0)
                self.assertEqual(self.pushes, ["request_push"])

    def test_a_read_warns_of_a_failed_push_and_restarts_an_owed_one(self):
        state = bdw_push.state_dir(
            self.root / ".beads", {"XDG_STATE_HOME": str(self.root / "state")})
        state.mkdir(parents=True)
        (state / "pending").touch()
        (state / "last-failure.json").write_text(
            '{"time": "noon", "reason": "no route"}')
        code, out, err = self.show()
        self.assertEqual((code, out), (0, "{}\n"))
        self.assertIn("warning: the last push of this Beads database to its "
                      "Dolt remote failed (noon: no route)", err)
        self.assertEqual(self.pushes, ["resume_push"])
        self.assertEqual(self.show(BD_NO_PUSH="1"), (0, "{}\n", ""))

    def test_a_push_step_that_breaks_does_not_change_the_exit(self):
        def explode(*_):
            raise RuntimeError("boom")
        with mock.patch.object(bdw_push, "request_push", explode):
            self.assertEqual(
                self.claim(),
                (0, "", "bdw: warning: the push step failed: boom\n"))

    def test_a_write_that_fails_asks_for_none(self):
        self.answer("", "Error: claimed by someone else\n", 1)
        self.assert_fails(self.claim(), 1, "claimed by someone else")
        self.assertEqual(self.pushes, [])

    def test_a_verb_that_writes_asks_for_none_until_it_has_written(self):
        @on_beads
        def verb(call, bd):
            bd.read("show", "x-1")
            raise call.usage_error("somebody else holds it")
        code, _, err = self.run_verb(verb, "issue", "claim", "open", "x-1")
        self.assertEqual(code, 2)
        self.assertIn("error: somebody else holds it\nusage: bdw issue claim",
                      err)
        self.assertEqual(self.pushes, [])

    def test_a_verb_that_stops_after_a_write_still_asks_for_a_push(self):
        @on_beads
        def verb(call, bd):
            bd.write("update", "x-1")
            self.answer("", "Error: no\n", 1)
            bd.write("close", "x-1")
        self.assert_fails(
            self.run_verb(verb, "issue", "claim", "open", "x-1"), 1, "no")
        self.assertEqual(self.pushes, ["request_push"])

    def test_a_read_verb_cannot_write(self):
        @on_beads
        def verb(call, bd):
            bd.write("update", "x-1")
        with self.assertRaisesRegex(RuntimeError, "says it reads"):
            self.run_verb(verb, "issue", "show", "x-1")
        self.assertNotIn("update x-1 --json", self.calls())


if __name__ == "__main__":
    unittest.main()
