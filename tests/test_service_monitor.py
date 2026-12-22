
import unittest
import requests
import time

from unittest.mock import Mock, patch
from collector import service_monitor as sm


class TestServiceMonitor(unittest.TestCase):

    def setUp(self):
        sm.SERVICE_CACHE.clear()
        sm.NEXT_CHECK.clear()

        self.service = {
            "name": "GitHub API",
            "url": "https://api.github.com",
            "interval": 120
        }

    def tearDown(self):
        sm.SERVICE_CACHE.clear()
        sm.NEXT_CHECK.clear()

    def mock_response(self, status_code, headers=None, text=""):
        response = Mock()
        response.status_code = status_code
        response.headers = headers or {}
        response.text = text

        return response

    @patch("collector.service_monitor.requests.get")
    def test_service_up(self, mock_get):
        mock_get.return_value = self.mock_response(200)

        result = sm.check_service(self.service)

        self.assertEqual(result["status"], "UP")
        self.assertEqual(result["status_code"], 200)

    @patch("collector.service_monitor.requests.get")
    def test_service_degraded(self, mock_get):
        mock_get.return_value = self.mock_response(200)

        with patch(
            "collector.service_monitor.time.perf_counter",
            side_effect=[0, 1.5]
        ):
            result = sm.check_service(self.service)

        self.assertEqual(result["status"], "DEGRADED")

    @patch("collector.service_monitor.requests.get")
    def test_service_down(self, mock_get):
        mock_get.return_value = self.mock_response(503)

        result = sm.check_service(self.service)

        self.assertEqual(result["status"], "DOWN")

    @patch("collector.service_monitor.requests.get")
    def test_access_restricted(self, mock_get):
        mock_get.return_value = self.mock_response(403)

        result = sm.check_service(self.service)

        self.assertEqual(result["status"], "RESTRICTED")

    @patch("collector.service_monitor.requests.get")
    def test_github_rate_limit(self, mock_get):
        mock_get.return_value = self.mock_response(
            403,
            headers={"X-RateLimit-Remaining": "0"}
        )

        result = sm.check_service(self.service)

        self.assertEqual(result["status"], "RATE_LIMITED")

    @patch("collector.service_monitor.requests.get")
    def test_http_429(self, mock_get):
        mock_get.return_value = self.mock_response(429)

        result = sm.check_service(self.service)

        self.assertEqual(result["status"], "RATE_LIMITED")

    @patch("collector.service_monitor.requests.get")
    def test_request_timeout(self, mock_get):
        mock_get.side_effect = requests.exceptions.Timeout

        result = sm.check_service(self.service)

        self.assertEqual(result["status"], "DOWN")
        self.assertEqual(result["error"], "Request timeout")

    @patch("collector.service_monitor.requests.get")
    def test_connection_error(self, mock_get):
        mock_get.side_effect = (
            requests.exceptions.ConnectionError
        )

        result = sm.check_service(self.service)

        self.assertEqual(result["status"], "DOWN")
        self.assertEqual(result["error"], "Connection failed")

    @patch("collector.service_monitor.requests.get")
    def test_cache_prevents_duplicate_requests(self, mock_get):
        mock_get.return_value = self.mock_response(200)

        with patch.object(sm, "SERVICES", [self.service]):
            first = sm.monitor_services()
            second = sm.monitor_services()

        mock_get.assert_called_once()
        self.assertEqual(first, second)

    @patch("collector.service_monitor.requests.get")
    def test_cache_expiration(self, mock_get):
        mock_get.return_value = self.mock_response(200)

        with patch.object(sm, "SERVICES", [self.service]):
            sm.monitor_services()

            sm.NEXT_CHECK["GitHub API"] = 0

            sm.monitor_services()

        self.assertEqual(mock_get.call_count, 2)

    @patch("collector.service_monitor.requests.get")
    def test_retry_after_backoff(self, mock_get):
        mock_get.return_value = self.mock_response(
            429,
            headers={"Retry-After": "300"}
        )

        with patch.object(sm, "SERVICES", [self.service]):
            with patch(
                "collector.service_monitor.time.monotonic",
                return_value=1000
            ):
                sm.monitor_services()
                sm.monitor_services()

        self.assertEqual(
            sm.NEXT_CHECK["GitHub API"],
            1300
        )

        mock_get.assert_called_once()

    @patch("collector.service_monitor.requests.get")
    def test_rate_limit_reset_backoff(self, mock_get):
        mock_get.return_value = self.mock_response(
            403,
            headers={
                "X-RateLimit-Remaining": "0",
                "X-RateLimit-Reset": "2600"
            }
        )

        with patch(
            "collector.service_monitor.time.time",
            return_value=2000
        ):
            with patch(
                "collector.service_monitor.time.monotonic",
                return_value=1000
            ):
                sm.check_service(self.service)

        self.assertEqual(
            sm.NEXT_CHECK["GitHub API"],
            1605
        )


if __name__ == "__main__":
    unittest.main()
