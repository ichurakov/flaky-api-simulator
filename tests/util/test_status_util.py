import unittest
from unittest.mock import patch

from fastapi import status

from app.util.status_util import StatusUtil


class TestStatusUtil(unittest.TestCase):

    @patch("app.util.status_util.random.choice")
    def test_get_random_http_status_returns_random_choice_result(self, mock_choice):
        mock_choice.return_value = status.HTTP_400_BAD_REQUEST

        result = StatusUtil.get_random_http_status()

        self.assertEqual(status.HTTP_400_BAD_REQUEST, result)

    @patch("app.util.status_util.random.choice")
    def test_get_random_http_status_uses_expected_statuses(self, mock_choice):
        mock_choice.return_value = status.HTTP_200_OK

        StatusUtil.get_random_http_status()

        mock_choice.assert_called_once_with([
            status.HTTP_200_OK,
            status.HTTP_200_OK,
            status.HTTP_200_OK,
            status.HTTP_400_BAD_REQUEST,
            status.HTTP_500_INTERNAL_SERVER_ERROR,
        ])
