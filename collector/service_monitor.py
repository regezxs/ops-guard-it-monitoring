
import requests
import time
import json

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime


SERVICES = [
    {
        "name": "Google",
        "url": "https://www.google.com",
        "interval": 30
    },
    {
        "name": "GitHub API",
        "url": "https://api.github.com",
        "interval": 120
    },
    {
        "name": "JSONPlaceholder API",
        "url": "https://jsonplaceholder.typicode.com/posts/1",
        "interval": 30
    }
]

TIMEOUT = 5
LATENCY_THRESHOLD_MS = 1000
DEFAULT_INTERVAL = 30
DEFAULT_BACKOFF = 60

SERVICE_CACHE = {}
NEXT_CHECK = {}


def calculate_backoff(response, interval):
    delays = [interval, DEFAULT_BACKOFF]

    retry_after = response.headers.get("Retry-After")
    rate_reset = response.headers.get("X-RateLimit-Reset")

    if retry_after:
        try:
            delays.append(float(retry_after))
        except ValueError:
            try:
                retry_date = parsedate_to_datetime(retry_after)
                delays.append(retry_date.timestamp() - time.time())
            except (ValueError, TypeError, OverflowError):
                pass

    if rate_reset:
        try:
            delays.append(float(rate_reset) - time.time() + 5)
        except ValueError:
            pass

    return max(delays)


def check_service(service):
    name = service["name"]
    interval = service.get("interval", DEFAULT_INTERVAL)

    result = {
        "name": name,
        "url": service["url"],
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": "UNKNOWN",
        "status_code": None,
        "response_time_ms": None,
        "error": None
    }

    next_interval = interval
    start_time = time.perf_counter()

    try:
        response = requests.get(
            service["url"],
            timeout=TIMEOUT,
            headers={
                "User-Agent": "OpsGuard-IT-Monitoring/1.0"
            }
        )

        elapsed = (
            time.perf_counter() - start_time
        ) * 1000

        result["status_code"] = response.status_code
        result["response_time_ms"] = round(elapsed, 2)

        remaining = response.headers.get(
            "X-RateLimit-Remaining"
        )

        is_rate_limited = (
            response.status_code == 429
            or (
                response.status_code == 403
                and (
                    remaining == "0"
                    or "Retry-After" in response.headers
                    or "rate limit" in response.text.lower()
                )
            )
        )

        if 200 <= response.status_code < 300:
            if elapsed >= LATENCY_THRESHOLD_MS:
                result["status"] = "DEGRADED"
            else:
                result["status"] = "UP"

        elif is_rate_limited:
            result["status"] = "RATE_LIMITED"
            result["error"] = "API rate limit exceeded"

            next_interval = calculate_backoff(
                response,
                interval
            )

        elif response.status_code in (401, 403):
            result["status"] = "RESTRICTED"
            result["error"] = f"HTTP {response.status_code}"

        else:
            result["status"] = "DOWN"
            result["error"] = f"HTTP {response.status_code}"

    except requests.exceptions.Timeout:
        result["status"] = "DOWN"
        result["error"] = "Request timeout"

    except requests.exceptions.ConnectionError:
        result["status"] = "DOWN"
        result["error"] = "Connection failed"

    except requests.exceptions.RequestException as error:
        result["status"] = "DOWN"
        result["error"] = str(error)

    SERVICE_CACHE[name] = result
    NEXT_CHECK[name] = time.monotonic() + next_interval

    return result


def monitor_services():
    results = []

    for service in SERVICES:
        name = service["name"]

        if (
            name not in SERVICE_CACHE
            or time.monotonic() >= NEXT_CHECK.get(name, 0)
        ):
            result = check_service(service)
        else:
            result = SERVICE_CACHE[name].copy()

        results.append(result)

    return results


if __name__ == "__main__":
    results = monitor_services()
    print(json.dumps(results, indent=4))
