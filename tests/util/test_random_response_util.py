import datetime
import json
import unittest

from app.schema.random_result import RandomResult
from app.util.random_response_util import RandomResponseUtil


class TestRandomResponseUtil(unittest.TestCase):

    def test_create_json_response_returns_response_with_status_and_api_version(self):
        requested_at = datetime.datetime(2026, 1, 1, 12, 0, tzinfo=datetime.timezone.utc)
        responded_at = datetime.datetime(2026, 1, 1, 12, 0, 1, tzinfo=datetime.timezone.utc)

        random_result = RandomResult(
            status_code=200,
            message="ok",
            requested_at=requested_at,
            responded_at=responded_at,
        )

        response = RandomResponseUtil.create_json_response(random_result, api_version=2)

        self.assertEqual(200, response.status_code)

        body = json.loads(response.body.decode("utf-8"))
        self.assertEqual(200, body["status_code"])
        self.assertEqual("ok", body["message"])
        self.assertEqual(2, body["API version"])
        self.assertEqual(1000.0, body["delay_ms"])

    def test_create_json_response_contains_serialized_datetimes(self):
        requested_at = datetime.datetime(2026, 1, 1, 12, 0, tzinfo=datetime.timezone.utc)
        responded_at = datetime.datetime(2026, 1, 1, 12, 0, 0, 500000, tzinfo=datetime.timezone.utc)

        random_result = RandomResult(
            status_code=500,
            message="error",
            requested_at=requested_at,
            responded_at=responded_at,
        )

        response = RandomResponseUtil.create_json_response(random_result, api_version=1)

        body = json.loads(response.body.decode("utf-8"))
        self.assertEqual("2026-01-01T12:00:00+00:00", body["requested_at"])
        self.assertEqual("2026-01-01T12:00:00.500000+00:00", body["responded_at"])
        self.assertEqual(500.0, body["delay_ms"])
