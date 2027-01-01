"""Tests for database.py, run them with python -m unittest"""

import unittest

from database import (
    described_ids,
    load_fits,
    open_database,
    save_description,
    save_fit,
    save_roles,
    set_status,
    unreviewed_ids,
    unscored_descriptions,
)

ROLE = {
    "id": "abc",
    "company_name": "Some Company",
    "title": "Software Intern",
    "url": "https://example.com",
}


class DatabaseTest(unittest.TestCase):
    # :memory: makes a temporary database, so tests never touch the real one
    def setUp(self):
        self.db = open_database(":memory:")
        self.addCleanup(self.db.close)

    def test_new_role_gets_saved(self):
        self.assertEqual(save_roles(self.db, [ROLE]), 1)
        saved = self.db.execute("SELECT id, status FROM roles").fetchall()
        self.assertEqual(saved, [("abc", "new")])

    def test_same_role_is_only_saved_once(self):
        save_roles(self.db, [ROLE])
        self.assertEqual(save_roles(self.db, [ROLE]), 0)

    # running the tool again shouldn't forget what I already applied to
    def test_saving_again_keeps_the_status(self):
        save_roles(self.db, [ROLE])
        set_status(self.db, "abc", "applied")
        save_roles(self.db, [ROLE])
        status = self.db.execute("SELECT status FROM roles").fetchone()
        self.assertEqual(status, ("applied",))

    def test_reviewed_roles_are_left_out(self):
        save_roles(self.db, [ROLE, {**ROLE, "id": "def"}])
        set_status(self.db, "abc", "skipped")
        self.assertEqual(unreviewed_ids(self.db), {"def"})

    # only one of the two gets a description, so only that one should come back
    def test_described_roles(self):
        save_roles(self.db, [ROLE, {**ROLE, "id": "def"}])
        save_description(self.db, "abc", "Python and SQL")
        self.assertEqual(described_ids(self.db), {"abc"})

    # scoring takes a while, so a role should only go to the AI once
    def test_scored_roles_are_not_scored_again(self):
        save_roles(self.db, [ROLE, {**ROLE, "id": "def"}])
        save_description(self.db, "abc", "Python")
        save_description(self.db, "def", "Java")
        save_fit(self.db, "abc", 4, "Knows Python", ["SQL", "Docker"])
        self.assertEqual(unscored_descriptions(self.db), {"def": "Java"})
        expected = {"score": 4, "reason": "Knows Python", "missing": "SQL, Docker"}
        self.assertEqual(load_fits(self.db), {"abc": expected})


if __name__ == "__main__":
    unittest.main()
