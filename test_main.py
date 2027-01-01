"""Tests for main.py, run them with python -m unittest"""

import json
import unittest
from unittest.mock import patch

from database import (
    described_ids,
    load_fits,
    open_database,
    save_description,
    save_roles,
    unreviewed_ids,
)
from main import (
    matches_degree,
    matches_keywords,
    matches_term,
    rank_roles,
    review_roles,
    save_descriptions,
    score_location,
    score_new_roles,
)


# fills in the parts of a role that a test doesn't care about
def make_role(location="Austin, TX", company="Some Company", role_id="abc"):
    return {
        "id": role_id,
        "company_name": company,
        "title": "Software Intern",
        "locations": [location],
        "url": "https://example.com",
        "date_posted": 1_798_000_000,
    }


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


class RankingTest(unittest.TestCase):
    def test_local_then_remote_then_the_rest(self):
        other = make_role("Austin, TX")
        remote = make_role("Remote in USA")
        local = make_role("Las Vegas, NV")
        self.assertEqual(rank_roles([other, remote, local], {}), [local, remote, other])

    # a great fit anywhere beats a bad fit nearby, and no score lands in between
    def test_fit_comes_before_location(self):
        bad_local = make_role("Las Vegas, NV", role_id="bad")
        unscored = make_role(role_id="unscored")
        good = make_role(role_id="good")
        fits = {"bad": {"score": 2}, "good": {"score": 5}}
        ranked = rank_roles([bad_local, unscored, good], fits)
        self.assertEqual(ranked, [good, unscored, bad_local])

    def test_unlv_in_company_name(self):
        self.assertEqual(score_location(make_role(company="UNLV")), 2)

    # remote roles in other countries usually need you to live there
    def test_remote_outside_usa(self):
        self.assertEqual(score_location(make_role("Remote in Canada")), 0)

    # roles come in newest first, ranking shouldn't mess that up
    def test_ties_keep_their_order(self):
        newer = make_role("Austin, TX")
        older = make_role("Boston, MA")
        self.assertEqual(rank_roles([newer, older], {}), [newer, older])


# print is patched so the error messages don't clutter up the test output
@patch("builtins.print")
@patch("main.fetch_description")
class SaveDescriptionsTest(unittest.TestCase):
    def setUp(self):
        self.db = open_database(":memory:")
        self.addCleanup(self.db.close)
        self.roles = [make_role(role_id=role_id) for role_id in ("1", "2", "3")]
        save_roles(self.db, self.roles)

    # downloading everything again on every run would be slow and rude to the job sites
    def test_only_downloads_once(self, fetch_description, _print):
        fetch_description.return_value = "Python and SQL"
        self.assertEqual(save_descriptions(self.db, self.roles), 3)
        self.assertEqual(save_descriptions(self.db, self.roles), 0)
        self.assertEqual(fetch_description.call_count, 3)

    # the first job closed and the second is on a site that isn't supported
    def test_keeps_going_when_one_is_missing(self, fetch_description, _print):
        fetch_description.side_effect = [OSError("404"), None, "Python and SQL"]
        self.assertEqual(save_descriptions(self.db, self.roles), 1)
        self.assertEqual(described_ids(self.db), {"3"})


# the resume and the AI are both made up here, so this doesn't need Ollama
@patch("builtins.print")
@patch("main.read_resume", return_value="My resume")
@patch("main.score_role")
class ScoreNewRolesTest(unittest.TestCase):
    # one cut off answer shouldn't stop the rest, and it gets another try next time
    def test_bad_answer_is_skipped(self, score_role, _read_resume, _print):
        db = open_database(":memory:")
        self.addCleanup(db.close)
        roles = [make_role(role_id=role_id) for role_id in ("1", "2", "3")]
        save_roles(db, roles)
        # role 3 has no description, so the AI should never see it
        save_description(db, "1", "Java")
        save_description(db, "2", "Python")
        good_answer = {"score": 4, "reason": "Knows Python", "qualifications": []}
        score_role.side_effect = [json.JSONDecodeError("cut off", "", 0), good_answer]
        score_new_roles(db, roles)
        self.assertEqual(list(load_fits(db)), ["2"])


# same idea here, the roles would clutter up the test output
@patch("builtins.print")
class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.db = open_database(":memory:")
        self.addCleanup(self.db.close)
        self.roles = [make_role(role_id=role_id) for role_id in ("1", "2", "3")]
        save_roles(self.db, self.roles)

    # stands in for me typing: applied, enter, skip
    @patch("builtins.input", side_effect=["a", "", "s"])
    def test_only_later_roles_are_left(self, _input, _print):
        review_roles(self.db, self.roles, {})
        self.assertEqual(unreviewed_ids(self.db), {"2"})

    @patch("builtins.input", side_effect=["s", "q"])
    def test_quitting_keeps_earlier_answers(self, _input, _print):
        review_roles(self.db, self.roles, {})
        self.assertEqual(unreviewed_ids(self.db), {"2", "3"})


if __name__ == "__main__":
    unittest.main()
