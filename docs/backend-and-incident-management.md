
# Backend API and Incident Management

## 1. Overview

The OpsGuard backend provides a REST API for infrastructure
monitoring, service health analysis, operational indicators
and incident lifecycle management.

The API connects to PostgreSQL and receives monitoring
events directly from Alertmanager.

## 2. Technology Stack

- Python
- FastAPI
- Uvicorn
- PostgreSQL
- Psycopg 3
- Pydantic
- REST API
- JSON Webhooks
- Swagger / OpenAPI

## 3. Backend Architecture

    Python Collector
          |
          v
      PostgreSQL <-------- FastAPI
          ^                   ^
          |                   |
    Incident Storage     Alertmanager
                              |
                              v
                            Discord

The collector persists infrastructure metrics and service
health checks.

Alertmanager delivers incident notifications to FastAPI
while maintaining Discord notifications.

FastAPI provides operational data for the frontend.

## 4. API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Application information |
| GET | /health | API and database health |
| GET | /api/overview | Operational summary |
| GET | /api/infrastructure | Infrastructure history |
| GET | /api/infrastructure/latest | Latest infrastructure metrics |
| GET | /api/services | Latest service health checks |
| GET | /api/services/{id}/history | Service check history |
| GET | /api/incidents | Incident listing and filters |
| GET | /api/incidents/{id} | Incident details |
| GET | /api/incidents/{id}/history | Incident event history |
| PATCH | /api/incidents/{id}/acknowledge | Acknowledge an incident |
| POST | /api/webhooks/alertmanager | Process monitoring alerts |

## 5. Database Integration

The backend uses Psycopg 3 to connect to PostgreSQL.

Implemented database practices:

- Parameterized SQL queries
- Environment-based credentials
- Transaction management
- Dictionary-based query results
- Connection timeout
- Row-level locking
- Advisory transaction locks
- Database constraints

The latest service checks are retrieved using
LEFT JOIN LATERAL queries.

## 6. Incident Lifecycle

Supported incident states:

- OPEN
- ACKNOWLEDGED
- RESOLVED

Firing alerts create incidents automatically.

Operators can acknowledge open incidents through
the REST API.

Resolved alerts update the incident status and
record the recovery timestamp.

Every lifecycle transition is stored in the
incident_history table.

## 7. Alertmanager Integration

Alertmanager routes notifications to five receivers:

- Backend webhook
- Critical Discord channel
- High severity Discord channel
- Warning Discord channel
- General Discord channel

The backend receives both firing and resolved events.

Incident identification uses the alert fingerprint
and alert start timestamp.

Repeated notifications for the same incident are
ignored to prevent duplicate records.

## 8. Controlled Incident Simulation

Date: December 22, 2026

Incident: ExporterDown

Severity: Critical

Category: Monitoring

The Python metrics exporter was intentionally stopped
to simulate a monitoring infrastructure failure.

Prometheus detected the failure and Alertmanager
delivered the notification to FastAPI.

The incident was automatically persisted in PostgreSQL.

### Incident Timeline (UTC)

| Event | Timestamp |
|-------|-----------|
| Alert start | 13:39:30 |
| Incident created | 13:39:41 |
| Operator acknowledgment | 13:41:02 |
| Alert resolved | 13:41:45 |
| Resolution persisted | 13:42:41 |

### Operational Results

- Incident registration delay: approximately 11.8 seconds
- Time to acknowledgment: approximately 92 seconds
- Alert duration: 135 seconds
- Final incident status: RESOLVED
- Incident history records: 3

These results represent a single controlled simulation,
not historical MTTR or MTTA averages.

## 9. Validation Results

| Test | Result |
|------|--------|
| API health check | PASS |
| PostgreSQL connectivity | PASS |
| Infrastructure queries | PASS |
| Service history queries | PASS |
| Operational overview | PASS |
| Incident filtering | PASS |
| Missing incident HTTP 404 | PASS |
| Alertmanager configuration | PASS |
| Webhook processing | PASS |
| Automatic incident creation | PASS |
| Incident acknowledgment | PASS |
| Automatic incident resolution | PASS |
| Duplicate firing notification | PASS |
| Duplicate resolved notification | PASS |
| Invalid acknowledgment HTTP 409 | PASS |
| Incident history integrity | PASS |
| Existing automated collector tests | 17/17 PASS |

Backend integration tests were executed manually.

The automated test suite covers collector alert rules,
service monitoring, caching and rate-limit handling.

## 10. Running the Backend

From the project root, activate the Python
virtual environment.

    source .venv/bin/activate

Install the backend dependencies.

    pip install -r backend/requirements.txt

Ensure PostgreSQL is running and the local .env
file contains the required database credentials.

Start the API.

    python -m uvicorn backend.app.main:app \
        --host 127.0.0.1 \
        --port 8000 \
        --reload

## 11. API Documentation

- Swagger: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- Health: http://127.0.0.1:8000/health

## 12. Security and Limitations

The current implementation is intended for a
local development and portfolio environment.

- Database credentials are excluded from version control.
- Discord webhook secrets are stored in ignored files.
- The API is bound to the local loopback interface.
- Authentication and role-based authorization are not implemented.
- Operator identity is supplied by the API client.
- Webhook authentication is not implemented.
- Complete out-of-order event reconciliation is not implemented.
- Historical alerts are not imported retroactively.
- Latest stored metrics may become stale if collection stops.
- Automated backend integration tests remain a future improvement.

## 13. Next Steps

- Develop the OpsGuard Operations Center frontend.
- Integrate operational indicators and incident management.
- Implement GitHub Actions continuous integration.
- Complete architecture and project documentation.
