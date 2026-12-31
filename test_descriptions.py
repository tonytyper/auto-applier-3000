"""Tests for descriptions.py, run them with python -m unittest"""

import unittest
from unittest.mock import patch

from descriptions import fetch_description, html_to_text


# fetch_json is patched with made up jobs, so these don't need the internet
@patch("descriptions.fetch_json")
class FetchDescriptionTest(unittest.TestCase):
    def test_greenhouse(self, fetch_json):
        fetch_json.return_value = {"content": "&lt;p&gt;Python &amp;amp; SQL&lt;/p&gt;"}
        url = "https://job-boards.greenhouse.io/acme/jobs/123"
        self.assertEqual(fetch_description(url), "Python & SQL")
        # makes sure the company and job id ended up in the right spots
        fetch_json.assert_called_with("https://boards-api.greenhouse.io/v1/boards/acme/jobs/123")

    # leaving out the lists would lose most of the requirements
    def test_lever_includes_the_lists(self, fetch_json):
        fetch_json.return_value = {
            "description": "<p>About us</p>",
            "lists": [{"text": "Requirements", "content": "<li>Python</li>"}],
        }
        url = "https://jobs.lever.co/acme/ab-12/apply"
        self.assertEqual(fetch_description(url), "About us Requirements Python")
        fetch_json.assert_called_with("https://api.lever.co/v0/postings/acme/ab-12")

    def test_ashby_picks_the_right_job(self, fetch_json):
        fetch_json.return_value = {
            "jobs": [
                {"id": "ab-11", "descriptionHtml": "<p>Wrong job</p>"},
                {"id": "ab-12", "descriptionHtml": "<p>Right job</p>"},
            ]
        }
        url = "https://jobs.ashbyhq.com/acme/ab-12/application?embed=true"
        self.assertEqual(fetch_description(url), "Right job")
        fetch_json.assert_called_with("https://api.ashbyhq.com/posting-api/job-board/acme")

    # jobs disappear from the board once they close
    def test_ashby_job_is_gone(self, fetch_json):
        fetch_json.return_value = {"jobs": []}
        self.assertIsNone(fetch_description("https://jobs.ashbyhq.com/acme/ab-12"))

    def test_smartrecruiters_skips_sections_without_text(self, fetch_json):
        fetch_json.return_value = {
            "jobAd": {"sections": {"job": {"text": "<p>Python</p>"}, "videos": {"urls": []}}}
        }
        url = "https://jobs.smartrecruiters.com/Acme/123"
        self.assertEqual(fetch_description(url), "Python")
        fetch_json.assert_called_with(
            "https://api.smartrecruiters.com/v1/companies/Acme/postings/123"
        )

    def test_unsupported_site(self, fetch_json):
        self.assertIsNone(fetch_description("https://example.com/jobs/123"))
        fetch_json.assert_not_called()


class HtmlToTextTest(unittest.TestCase):
    def test_words_stay_apart(self):
        self.assertEqual(html_to_text("<li>Python</li><li>SQL</li>"), "Python SQL")

    # "&lt;" is a real less than sign here, not the start of a tag
    def test_keeps_less_than_signs(self):
        self.assertEqual(html_to_text("<p>&lt;2 years, GPA &gt;3.0</p>"), "<2 years, GPA >3.0")


if __name__ == "__main__":
    unittest.main()
