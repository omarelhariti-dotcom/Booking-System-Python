import tempfile
import unittest
from pathlib import Path

from database import CSVStorage
from users import UserManager
from bookings import BookingManager


class BookingSystemTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.storage_path = Path(self.temp_dir.name) / "test_data.csv"
        self.storage = CSVStorage(self.storage_path)
        self.users = UserManager(self.storage)
        self.bookings = BookingManager(self.storage)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_add_user_creates_unique_id_and_saves_data(self) -> None:
        first_id = self.users.add_user("Alice Smith", "alice@example.com", age="30", gender="F")
        second_id = self.users.add_user("Bob Jones", "bob@example.com", age="25", gender="M")

        self.assertEqual(first_id, 1)
        self.assertEqual(second_id, 2)
        self.assertTrue(self.storage_path.exists())
        self.assertEqual(len(self.users.list_users()), 2)

    def test_add_user_rejects_invalid_email(self) -> None:
        with self.assertRaises(ValueError):
            self.users.add_user("Alice", "invalid-email", age="30", gender="F")

    def test_book_date_prevents_duplicates(self) -> None:
        self.users.add_user("Alice Smith", "alice@example.com", age="30", gender="F")
        self.users.add_user("Bob Jones", "bob@example.com", age="25", gender="M")

        self.bookings.book_date(1, "2026-08-10")

        with self.assertRaises(ValueError):
            self.bookings.book_date(2, "2026-08-10")


if __name__ == "__main__":
    unittest.main()
