import datetime
import unittest
from unittest.mock import patch

from app.util.date_util import utc_now


class TestDateUtil(unittest.TestCase):

    @patch("app.util.date_util.datetime.datetime")
    def test_utc_now_returns_timezone_aware_utc_datetime(self, mock_datetime):
        expected = datetime.datetime(2026, 1, 1, 12, 0, tzinfo=datetime.timezone.utc)
        mock_datetime.now.return_value = expected

        result = utc_now()

        self.assertEqual(expected, result)
        mock_datetime.now.assert_called_once_with(datetime.timezone.utc)
