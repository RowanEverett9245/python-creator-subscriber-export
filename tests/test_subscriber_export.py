import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from subscriber_export import export_active_subscribers


class SubscriberExportTest(unittest.TestCase):
    def test_paused_subscribers_are_excluded(self):
        rows = [
            {"subscriber_id": "a", "email": "a@example.com", "status": "active"},
            {"subscriber_id": "b", "email": "b@example.com", "status": "paused"},
        ]
        self.assertEqual(export_active_subscribers(rows).decode(),
                         "subscriber_id,email\r\na,a@example.com\r\n")


if __name__ == "__main__":
    unittest.main()
