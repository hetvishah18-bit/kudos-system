import tempfile
import unittest
from pathlib import Path

from models import (
    create_kudos,
    delete_kudos,
    get_all_kudos,
    get_connection,
    get_visible_kudos,
    hide_kudos,
    initialize_database,
    list_users,
)


class KudosSystemTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_kudos.db"
        initialize_database(self.db_path)
        self.connection = get_connection(self.db_path)

        users = list_users(self.connection)
        self.admin_id = next(user["id"] for user in users if user["is_admin"])
        employees = [user for user in users if not user["is_admin"]]
        self.sender_id = employees[0]["id"]
        self.recipient_id = employees[1]["id"]

    def tearDown(self):
        self.connection.close()
        self.temp_dir.cleanup()

    def test_create_valid_kudos(self):
        success, errors = create_kudos(
            self.connection,
            self.sender_id,
            self.recipient_id,
            "Great teamwork on the client demo!",
        )
        self.assertTrue(success)
        self.assertEqual(errors, [])
        self.assertEqual(len(get_visible_kudos(self.connection)), 1)

    def test_reject_self_kudos(self):
        success, errors = create_kudos(
            self.connection,
            self.sender_id,
            self.sender_id,
            "I did a great job.",
        )
        self.assertFalse(success)
        self.assertIn("You cannot give kudos to yourself.", errors)

    def test_reject_empty_message(self):
        success, errors = create_kudos(
            self.connection,
            self.sender_id,
            self.recipient_id,
            "   ",
        )
        self.assertFalse(success)
        self.assertIn("Message is required.", errors)

    def test_reject_message_over_500_characters(self):
        success, errors = create_kudos(
            self.connection,
            self.sender_id,
            self.recipient_id,
            "x" * 501,
        )
        self.assertFalse(success)
        self.assertIn("Message must be 500 characters or fewer.", errors)

    def test_admin_can_hide_kudos(self):
        create_kudos(
            self.connection,
            self.sender_id,
            self.recipient_id,
            "Thanks for helping with the deployment.",
        )
        kudos_id = get_all_kudos(self.connection)[0]["id"]

        success, errors = hide_kudos(
            self.connection,
            kudos_id,
            self.admin_id,
            "Inappropriate wording",
        )

        self.assertTrue(success)
        self.assertEqual(errors, [])
        self.assertEqual(len(get_visible_kudos(self.connection)), 0)

    def test_non_admin_cannot_hide_kudos(self):
        create_kudos(
            self.connection,
            self.sender_id,
            self.recipient_id,
            "Thanks for reviewing my code.",
        )
        kudos_id = get_all_kudos(self.connection)[0]["id"]

        success, errors = hide_kudos(
            self.connection,
            kudos_id,
            self.sender_id,
            "Trying to moderate without admin rights",
        )

        self.assertFalse(success)
        self.assertIn("Only administrators can moderate kudos.", errors)

    def test_admin_can_delete_kudos(self):
        create_kudos(
            self.connection,
            self.sender_id,
            self.recipient_id,
            "Excellent customer support.",
        )
        kudos_id = get_all_kudos(self.connection)[0]["id"]

        success, errors = delete_kudos(self.connection, kudos_id, self.admin_id)

        self.assertTrue(success)
        self.assertEqual(errors, [])
        self.assertEqual(len(get_all_kudos(self.connection)), 0)


if __name__ == "__main__":
    unittest.main()
