# Alerting, Notification Routing and Rate Limit Incident

## 1. Overview

OpsGuard integrates Prometheus, Alertmanager, Grafana and Discord to provide infrastructure monitoring, service health checks and automated incident notifications.

## 2. Notification Architecture

Python Collector → Prometheus → Alertmanager → Discord

Grafana provides operational visibility through 13 monitoring panels.

## 3. Severity-Based Routing

| Severity | Discord Channel | Repeat Interval |
|---|---|---|
| Critical | critical-alerts | 5 minutes |
| High | high-alerts | 15 minutes |
| Warning | warning-alerts | 1 hour |
| Default | general-alerts | 4 hours |

All receivers support firing and resolved notifications.

## 4. Incident Report

### Incident: GitHub API Rate Limit

During monitoring operations, the GitHub API returned HTTP 403 responses.

Investigation identified that the unauthenticated API request quota had been exhausted.

### Root Cause

- Frequent polling of the GitHub API.
- Exhaustion of the available request quota.
- Initial monitoring logic classified unsuccessful health checks as service unavailability.

### Corrective Actions

- Increased the GitHub API polling interval to 120 seconds.
- Implemented service-specific polling intervals.
- Implemented in-memory caching.
- Added automatic backoff.
- Added support for Retry-After and X-RateLimit-Reset headers.
- Distinguished rate limiting from access restrictions and service failures.
- Updated Prometheus alerting rules.
- Updated Grafana service status visualization.

### Results

Rate-limited responses are now classified as RATE_LIMITED and routed to the warning notification channel.

Successful checks are classified independently from service access restrictions and failures.

## 5. Service Status Classification

| Status | Meaning |
|---|---|
| UP | Successful health check |
| DEGRADED | Successful check with elevated latency |
| RATE_LIMITED | API request quota exceeded |
| RESTRICTED | Access denied |
| DOWN | Failed health check |
| UNKNOWN | Status not determined |

## 6. Automated Testing

The project contains 17 passing unit tests covering:

- Resource severity classification.
- HTTP response classification.
- Request timeouts.
- Connection failures.
- Cache behavior and expiration.
- Retry-After backoff.
- Rate limit reset handling.

Tests use mocked HTTP responses without consuming external API quotas.

Execution command:

`python -m unittest discover -s tests -v`

## 7. Operational Validation

- Prometheus and Alertmanager integration.
- Critical notification delivery.
- High severity notification delivery.
- Warning notification delivery.
- Default notification delivery.
- Incident recovery notifications.
- Grafana dashboard with 13 monitoring panels.

## 8. Security

Discord webhook URLs must be stored locally in:

`monitoring/alertmanager/secrets/`

Required files:

- critical.txt
- high.txt
- warning.txt
- general.txt

Each file must contain the corresponding Discord webhook URL.

Webhook credentials must never be committed to version control.

## 9. Limitations

- Service cache is stored in memory and resets when the collector restarts.
- External health checks represent availability from the monitoring environment.
- Cached results may not reflect immediate changes in external services.
- Infrastructure metrics represent the WSL monitoring environment.

## 10. Conclusion

OpsGuard demonstrates automated monitoring, incident detection, severity-based notification routing, API rate limit handling and operational recovery.

The project applies practical concepts of IT Operations, observability, incident management and resilient service monitoring.