"""Tests for matching.py, run them with python -m unittest"""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from matching import missing_requirements, read_resume, score_role

# what the model might send back for one job
ANSWER = {
    "qualifications": [
        {"name": "Python", "required": True, "met": True},
        {"name": "Java", "required": True, "met": False},
        {"name": "Docker", "required": False, "met": False},
    ],
    "reason": "Knows Python but not Java",
    "score": 3,
}


# these use a made up resume in a temporary folder, never my real one
class ReadResumeTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "resume.txt"

    # the extra lines and the hidden Notepad marker shouldn't be sent to the AI
    def test_cleans_up_the_text(self):
        self.path.write_text("\nPython and SQL\n\n", encoding="utf-8-sig")
        self.assertEqual(read_resume(self.path), "Python and SQL")

    # the error should say where to put the file
    def test_missing_resume(self):
        with self.assertRaisesRegex(ValueError, "resume.txt"):
            read_resume(self.path)

    def test_empty_resume(self):
        self.path.write_text("  \n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "empty"):
            read_resume(self.path)


class ScoreRoleTest(unittest.TestCase):
    # ask_model is patched, so this runs without Ollama and works on GitHub too
    @patch("matching.ask_model", return_value=json.dumps(ANSWER))
    def test_sends_everything_and_reads_the_answer(self, ask_model):
        answer = score_role("My resume", "Software Intern", "Python and Java needed")
        self.assertEqual(answer["score"], 3)
        prompt = ask_model.call_args.args[0]
        for text in ("My resume", "Software Intern", "Python and Java needed"):
            self.assertIn(text, prompt)

    # Docker is missing too, but it's optional so it shouldn't count against me
    def test_only_required_ones_are_missing(self):
        self.assertEqual(missing_requirements(ANSWER), ["Java"])


if __name__ == "__main__":
    unittest.main()
