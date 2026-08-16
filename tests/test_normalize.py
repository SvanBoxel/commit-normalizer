"""Unit tests for normalize_commit.py"""
import sys
import os
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from normalize_commit import (
    normalize,
    normalize_file,
    sentence_case,
    strip_trailing_punctuation,
    wrap_body_line,
    SUBJECT_SOFT_LIMIT,
    BODY_HARD_WRAP,
)


class TestSentenceCase(unittest.TestCase):
    def test_lowercase_first(self):
        self.assertEqual(sentence_case("fix the bug"), "Fix the bug")

    def test_already_capitalized(self):
        self.assertEqual(sentence_case("Fix the bug"), "Fix the bug")

    def test_empty(self):
        self.assertEqual(sentence_case(""), "")

    def test_single_char(self):
        self.assertEqual(sentence_case("a"), "A")

    def test_preserves_rest(self):
        self.assertEqual(sentence_case("fIX THE BUG"), "FIX THE BUG")


class TestStripTrailingPunctuation(unittest.TestCase):
    def test_trailing_period(self):
        self.assertEqual(strip_trailing_punctuation("Fix the bug."), "Fix the bug")

    def test_trailing_exclamation(self):
        self.assertEqual(strip_trailing_punctuation("Fix the bug!"), "Fix the bug")

    def test_no_punctuation(self):
        self.assertEqual(strip_trailing_punctuation("Fix the bug"), "Fix the bug")

    def test_multiple_trailing(self):
        self.assertEqual(strip_trailing_punctuation("Done..."), "Done")

    def test_comma(self):
        self.assertEqual(strip_trailing_punctuation("Add feature,"), "Add feature")

    def test_internal_period_preserved(self):
        self.assertEqual(strip_trailing_punctuation("Fix e.g. something"), "Fix e.g. something")


class TestWrapBodyLine(unittest.TestCase):
    def test_short_line_unchanged(self):
        line = "Short line."
        self.assertEqual(wrap_body_line(line), line)

    def test_long_line_wrapped(self):
        long = "a" * 80
        result = wrap_body_line(long, width=BODY_HARD_WRAP)
        for line in result.split("\n"):
            self.assertLessEqual(len(line), BODY_HARD_WRAP)

    def test_exact_limit(self):
        line = "a" * BODY_HARD_WRAP
        self.assertEqual(wrap_body_line(line), line)

    def test_wrap_at_word_boundary(self):
        words = " ".join(["word"] * 20)
        result = wrap_body_line(words, width=BODY_HARD_WRAP)
        for line in result.split("\n"):
            self.assertLessEqual(len(line), BODY_HARD_WRAP)


class TestNormalize(unittest.TestCase):
    def test_trims_leading_whitespace(self):
        self.assertEqual(normalize("  fix bug"), "Fix bug")

    def test_trims_trailing_whitespace(self):
        self.assertEqual(normalize("fix bug   \n\n"), "Fix bug")

    def test_capitalizes_subject(self):
        self.assertEqual(normalize("add new feature"), "Add new feature")

    def test_strips_trailing_period_from_subject(self):
        self.assertEqual(normalize("fix the bug."), "Fix the bug")

    def test_strips_trailing_exclamation_from_subject(self):
        self.assertEqual(normalize("fix the bug!"), "Fix the bug")

    def test_subject_only(self):
        self.assertEqual(normalize("update readme"), "Update readme")

    def test_blank_line_inserted_between_subject_and_body(self):
        msg = "fix bug\nThis is a description."
        result = normalize(msg)
        lines = result.split("\n")
        self.assertEqual(lines[0], "Fix bug")
        self.assertEqual(lines[1], "")
        self.assertEqual(lines[2], "This is a description.")

    def test_existing_blank_line_preserved(self):
        msg = "fix bug\n\nThis is a description."
        result = normalize(msg)
        lines = result.split("\n")
        self.assertEqual(lines[0], "Fix bug")
        self.assertEqual(lines[1], "")
        self.assertEqual(lines[2], "This is a description.")

    def test_body_lines_wrapped_at_72(self):
        long_body = "x" * 100
        msg = f"fix bug\n\n{long_body}"
        result = normalize(msg)
        body_lines = result.split("\n")[2:]
        for line in body_lines:
            self.assertLessEqual(len(line), BODY_HARD_WRAP)

    def test_empty_message(self):
        self.assertEqual(normalize(""), "")

    def test_message_with_only_whitespace(self):
        self.assertEqual(normalize("   \n\n  "), "")

    def test_multiline_body_preserved(self):
        msg = "fix bug\n\nFirst paragraph.\n\nSecond paragraph."
        result = normalize(msg)
        self.assertIn("First paragraph.", result)
        self.assertIn("Second paragraph.", result)

    def test_subject_soft_limit_not_enforced_strictly(self):
        # The normalizer does NOT truncate; subject length is preserved beyond soft limit
        long_subject = "a" * (SUBJECT_SOFT_LIMIT + 10)
        result = normalize(long_subject)
        # sentence_case capitalizes first char; total length should be unchanged
        self.assertEqual(len(result.strip()), SUBJECT_SOFT_LIMIT + 10)

    def test_git_trailers_preserved(self):
        msg = "feat: add thing\n\nBody text.\n\nNightshift-Task: commit-normalize\nNightshift-Ref: https://github.com/marcus/nightshift"
        result = normalize(msg)
        self.assertIn("Nightshift-Task: commit-normalize", result)
        self.assertIn("Nightshift-Ref: https://github.com/marcus/nightshift", result)


class TestNormalizeFile(unittest.TestCase):
    def _write_and_normalize(self, content: str) -> str:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as fh:
            fh.write(content)
            path = fh.name
        try:
            normalize_file(path)
            with open(path, "r") as fh:
                return fh.read()
        finally:
            os.unlink(path)

    def test_normalizes_file_in_place(self):
        result = self._write_and_normalize("fix bug.\n")
        self.assertIn("Fix bug", result)
        self.assertNotIn("fix bug.", result)

    def test_comment_lines_preserved(self):
        result = self._write_and_normalize("fix bug\n# This is a comment\n")
        self.assertIn("# This is a comment", result)

    def test_file_ends_with_newline(self):
        result = self._write_and_normalize("fix bug")
        self.assertTrue(result.endswith("\n"))


if __name__ == "__main__":
    unittest.main()
