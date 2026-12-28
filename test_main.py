"""Tests for the job title filter in main.py, run them with python -m unittest"""

import unittest

from main import matches_keywords


# unittest runs every method here that starts with test_
class MatchesKeywordsTest(unittest.TestCase):
    # the kind of roles I actually want to see
    def test_matching_titles(self):
        self.assertTrue(matches_keywords("Software Engineer Intern"))
        self.assertTrue(matches_keywords("Applied AI/ML Intern"))

    # companies capitalize titles however they want, so case shouldn't matter
    def test_ignores_case(self):
        self.assertTrue(matches_keywords("SOFTWARE intern"))

    # close to "software" but not a match
    def test_unrelated_title(self):
        self.assertFalse(matches_keywords("Hardware Intern"))

    # "training" and "brain" both have "ai" in them, this fails if the \b in main.py gets removed
    def test_keyword_inside_another_word(self):
        self.assertFalse(matches_keywords("Training Intern"))
        self.assertFalse(matches_keywords("Brain Health Intern"))


if __name__ == "__main__":
    unittest.main()
