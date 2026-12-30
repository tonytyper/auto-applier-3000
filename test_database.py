"""Tests for saving roles in database.py, run them with python -m unittest"""

import unittest

from database import open_database, save_roles

ROLE = {
    "id": "abc",
    "company_name": "Some Company",
    "title": "Software Intern",
    "url": "https://example.com",
}


class SaveRolesTest(unittest.TestCase):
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
        self.db.execute("UPDATE roles SET status = 'applied'")
        save_roles(self.db, [ROLE])
        status = self.db.execute("SELECT status FROM roles").fetchone()
        self.assertEqual(status, ("applied",))


if __name__ == "__main__":
    unittest.main()
