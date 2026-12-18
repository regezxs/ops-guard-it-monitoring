import requests
import time
import json

from datetime import datetime, timezone


SERVICES = [
    {
        "name": "Google",
        "url": "https://www.google.com"
    },
    {
        "name": "GitHub API",
        "url": "https://api.github.com"
    },
    {
        "name": "JSONPlaceholder API",
        "url": "https://jsonplaceholder.typicode.com/posts/1"
    }
]

TIMEOUT = 5
LATENCY_THRESHOLD_MS = 1000


def check_service(service):
    result = {
        "name": service["name"],
        "url": service["url"],
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": "UNKNOWN",
        "status_code": None,
        "response_time_ms": None,
        "error": None
    }

    start_time = time.perf_counter()

    try:
        response = requests.get(
            service["url"],
            timeout=TIMEOUT
        )

        elapsed = (
            time.perf_counter() - start_time
        ) * 1000

        result["status_code"] = response.status_code
        result["response_time_ms"] = round(elapsed, 2)

        if 200 <= response.status_code < 300:
            if elapsed >= LATENCY_THRESHOLD_MS:
                result["status"] = "DEGRADED"
            else:
                result["status"] = "UP"

        elif response.status_code in (401, 403):
            result["status"] = "RESTRICTED"
            result["error"] = f"HTTP {response.status_code}"

        elif response.status_code == 429:
            result["status"] = "RATE_LIMITED"
            result["error"] = "Too many requests"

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

    return result


def monitor_services():
    return [
        check_service(service)
        for service in SERVICES
    ]


if __name__ == "__main__":
    results = monitor_services()
    print(json.dumps(results, indent=4))
