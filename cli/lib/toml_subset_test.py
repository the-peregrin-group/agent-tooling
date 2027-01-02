"""Tests for lib.toml_subset.

Run from the cli/ directory:
    python3 -m unittest discover -s . -p '*_test.py'
"""

from __future__ import annotations

import unittest

from lib.toml_subset import TOMLSubsetError, parse


class AcceptedTest(unittest.TestCase):
    def test_a_file_with_everything_the_subset_has(self):
        self.assertEqual(
            parse('# a comment\n'
                  'top = "level"  # a trailing comment\n'
                  '\n'
                  '[ one ]  # a table\n'
                  'text = "with # and [brackets] = inside"\n'
                  '\tindented="no spaces needed"\n'
                  'port = 2_222\n'
                  'offset = -7\n'
                  'on = true\n'
                  'off = false # a comment\n'
                  '[two]\n'
                  'text = ""'),
            {"top": "level",
             "one": {"text": "with # and [brackets] = inside",
                     "indented": "no spaces needed", "port": 2222,
                     "offset": -7, "on": True, "off": False},
             "two": {"text": ""}})

    def test_an_empty_file_has_no_keys(self):
        for text in ("", "\n", "  \t", "# only a comment"):
            with self.subTest(text=text):
                self.assertEqual(parse(text), {})

    def test_an_array_may_span_lines_and_end_in_a_comma(self):
        for text in ('a = ["x", "y"]', 'a = [ "x","y", ]  # both\n',
                     'a = [\n  "x",  # the "first", ]\n\n  "y"\n  ,\n]\n'):
            with self.subTest(text=text):
                self.assertEqual(parse(text), {"a": ["x", "y"]})
        self.assertEqual(parse("a = []\nb = [\n# none\n]"), {"a": [], "b": []})

    def test_windows_line_endings_read_the_same(self):
        self.assertEqual(parse('[t]\r\na = "x"\r\nb = [\r\n"y"]\r\n'),
                         {"t": {"a": "x", "b": ["y"]}})

    def test_the_dots_in_a_table_name_are_part_of_the_name(self):
        self.assertEqual(parse('[docs]\na = 1\n[docs.site]\na = 2\n'),
                         {"docs": {"a": 1}, "docs.site": {"a": 2}})


class RefusedTest(unittest.TestCase):
    def test_what_is_outside_the_subset_names_its_line(self):
        for text, line, problem in (
                ('a = 1\njunk\n', 2, "expected"),
                ('= 1\n', 1, "expected"),
                ('a.b = 1\n', 1, "expected"),
                ('"a" = 1\n', 1, "expected"),
                ('\ufeffa = 1\n', 1, "expected"),
                ('\u00a0a = 1\n', 1, "expected"),
                ('a = 1\n\na = 2\n', 3, "duplicate key"),
                ('[t]\n[t]\n', 2, "duplicate table"),
                ('t = 1\n[t]\n', 2, "duplicate table"),
                ('[]\n', 1, "table header"),
                ('[t\n]\n', 1, "table header"),
                ('[[t]]\n', 1, "table header"),
                ('["t"]\n', 1, "table header"),
                ('[t.]\n', 1, "table header"),
                ('[t] a = 1\n', 1, "after the table header"),
                ('a = "x\n"\n', 1, "unterminated string"),
                ('a = "x\\n"\n', 1, "escape sequences"),
                ('a = "x" y\n', 1, "after the value"),
                ('a = """x"""\n', 1, "after the value"),
                ('a = "x"\u00a0\n', 1, "after the value"),
                ('a = 1 2\n', 1, "after the value"),
                ('a = ["x"] y\n', 1, "after the value"),
                ('a = ["x",\n\n', 1, "unterminated array"),
                ('a = ["x"', 1, "unterminated array"),
                ('a = [\n"x"\n"y"]\n', 3, "expected ',' or ']'"),
                ('a = ["x",,]\n', 1, "only quoted strings"),
                ('a = [,]\n', 1, "only quoted strings"),
                ('a = [\n1]\n', 2, "only quoted strings"),
                ('a = [["x"]]\n', 1, "only quoted strings"),
                ('a =\n', 1, "outside the supported"),
                ('a = # none\n', 1, "outside the supported"),
                ("a = 'x'\n", 1, "outside the supported"),
                ('a = x\n', 1, "outside the supported"),
                ('a = True\n', 1, "outside the supported"),
                ('a = 1.5\n', 1, "outside the supported"),
                ('a = 007\n', 1, "outside the supported"),
                ('a = 1__0\n', 1, "outside the supported"),
                ('a = \u0661\n', 1, "outside the supported"),
                ('a = 2027-01-02\n', 1, "outside the supported"),
                ('a = { b = 1 }\n', 1, "outside the supported"),
                ('a = 1\nb = "x\x00"\n', 2, "control character"),
                ('a = 1\n# x\x0c\n', 2, "control character"),
                ('a = 1\rb = 2\n', 1, "control character")):
            with self.subTest(text=text):
                with self.assertRaises(TOMLSubsetError) as caught:
                    parse(text)
                message = str(caught.exception)
                self.assertTrue(message.startswith(f"line {line}: "), message)
                self.assertIn(problem, message)

    def test_an_error_never_quotes_the_file(self):
        for text in ('token = s3kr1t\n', 'token = "s3kr1t\n',
                     'token = "x" s3kr1t\n', 's3kr1t\n', '[s3kr1t\n',
                     'token = "s3kr1t\\n"\n', 'token = [s3kr1t]\n',
                     'token = ["x" s3kr1t]\n', 's3kr1t = 1\ns3kr1t = 1\n',
                     '[s3kr1t]\n[s3kr1t]\n', 's3kr1t = =\n',
                     'token = "s3kr1t\x00"\n', '[t] s3kr1t\n'):
            with self.subTest(text=text):
                with self.assertRaises(TOMLSubsetError) as caught:
                    parse(text)
                self.assertNotIn("s3kr1t", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
