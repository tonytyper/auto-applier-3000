"""Tests for matching.py, run them with python -m unittest"""

import tempfile
import unittest
from pathlib import Path

from matching import read_resume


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


if __name__ == "__main__":
    unittest.main()
