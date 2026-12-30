"""Tests for the title, term and degree filters in main.py, run them with python -m unittest"""

import unittest

from main import matches_degree, matches_keywords, matches_term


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


class MatchesTermTest(unittest.TestCase):
    def test_one_of_several_terms(self):
        self.assertTrue(matches_term(["Summer 2027", "Fall 2027"]))

    # right season but the wrong year
    def test_different_year(self):
        self.assertFalse(matches_term(["Summer 2026"]))

    # the listings use "N/A" when a company doesn't say which term it is
    def test_unknown_term(self):
        self.assertFalse(matches_term(["N/A"]))


class MatchesDegreeTest(unittest.TestCase):
    def test_one_of_several_degrees(self):
        self.assertTrue(matches_degree(["Bachelor's", "Master's"]))

    # this is the main thing the filter is for
    def test_grad_students_only(self):
        self.assertFalse(matches_degree(["Master's", "PhD"]))

    # no degree listed doesn't mean I can't apply
    def test_no_degree_listed(self):
        self.assertTrue(matches_degree([]))


if __name__ == "__main__":
    unittest.main()
