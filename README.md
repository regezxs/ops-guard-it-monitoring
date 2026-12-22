
<div align="center">

# 🛡️ OpsGuard

### IT Operations, Infrastructure Monitoring & Incident Management

**Monitor. Detect. Investigate. Recover.**

[![CI](https://github.com/regezxs/ops-guard-it-monitoring/actions/workflows/ci.yml/badge.svg)](https://github.com/regezxs/ops-guard-it-monitoring/actions/workflows/ci.yml)
![Version](https://img.shields.io/badge/version-1.0.0-8B5CF6)
![Tests](https://img.shields.io/badge/tests-17%20passed-22C55E)
![Status](https://img.shields.io/badge/status-completed-22C55E)

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Prometheus](https://img.shields.io/badge/Prometheus-E6522C?style=for-the-badge&logo=prometheus&logoColor=white)
![Grafana](https://img.shields.io/badge/Grafana-F46800?style=for-the-badge&logo=grafana&logoColor=white)
![Linux](https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)

</div>

---

## 📌 Project Overview

OpsGuard is an end-to-end IT operations and observability
platform developed to simulate real-world infrastructure
monitoring, service health analysis, alert management and
incident response workflows.

The project combines infrastructure monitoring, external
service health checks, automated notifications, persistent
operational data and a custom web-based operations center.

Rather than simply displaying metrics, OpsGuard implements
a complete operational workflow:

**Detection → Alerting → Incident Registration →
Acknowledgment → Recovery → Historical Analysis**

This project was developed as a practical portfolio initiative
focused on IT Operations, Infrastructure, Observability,
Systems Integration and Backend Development.

---

## 🖥️ Operations Center

![OpsGuard Dashboard](images/frontend/dashboard-overview.png)

The custom Operations Center provides a centralized view of:

- CPU, memory and disk utilization
- External service availability
- HTTP status codes and response times
- Active and historical incidents
- Incident severity and operational status
- Infrastructure performance history
- Data freshness and collection timestamps

The frontend communicates directly with the FastAPI backend
and refreshes operational data every 15 seconds.

---

## 🏗️ System Architecture

```mermaid
flowchart TD

    HOST[Linux / WSL Infrastructure]
    EXT[External HTTP Services]

    HOST --> COL[Python Collector]
    EXT --> COL

    COL --> EXP[Prometheus Metrics Exporter]
    COL --> DB[(PostgreSQL)]

    EXP --> PROM[Prometheus]
    PROM --> GRAF[Grafana]
    PROM --> AM[Alertmanager]

    AM --> DIS[Discord Notifications]
    AM --> API[FastAPI Webhook]

    API --> DB
    DB --> API

    API --> FRONT[OpsGuard Operations Center]
    FRONT --> API

    GIT[GitHub Repository] --> CI[GitHub Actions]
    CI --> VALID[Code and Configuration Validation]

    classDef purple fill:#4c1d95,color:#fff,stroke:#a78bfa
    classDef blue fill:#1e3a8a,color:#fff,stroke:#60a5fa
    classDef green fill:#064e3b,color:#fff,stroke:#34d399

    class COL,EXP,API,FRONT purple
    class PROM,GRAF,AM,DIS blue
    class DB,CI,VALID green
```

### Architectural Responsibilities

| Component | Responsibility |
|---|---|
| Python Collector | Infrastructure metrics and HTTP health checks |
| Metrics Exporter | Exposes monitoring metrics |
| Prometheus | Metric collection and alert evaluation |
| Grafana | Infrastructure and service visualization |
| Alertmanager | Alert routing and recovery notifications |
| Discord | Severity-based operational notifications |
| PostgreSQL | Operational data and incident history |
| FastAPI | REST API and webhook processing |
| Operations Center | Monitoring and incident management interface |
| GitHub Actions | Automated code and configuration validation |

---

## 🚀 Core Features

### Infrastructure Monitoring

- CPU utilization
- Memory utilization
- Disk utilization
- Host identification
- Collection timestamps
- Resource severity classification
- Historical infrastructure metrics

![Infrastructure Monitoring](images/frontend/infrastructure-monitoring.png)

### External Service Monitoring

The following services are monitored:

| Service | Check Interval |
|---|---:|
| Google | 30 seconds |
| GitHub API | 120 seconds |
| JSONPlaceholder API | 30 seconds |

The monitoring engine evaluates HTTP responses,
response latency and connection failures.

Supported service classifications:

| Status | Description |
|---|---|
| UP | Successful health check |
| DEGRADED | Successful response with elevated latency |
| RATE_LIMITED | API request quota exceeded |
| RESTRICTED | Access denied or restricted |
| DOWN | Failed health check |
| UNKNOWN | No confirmed service status |

![Service Monitoring](images/frontend/service-monitoring.png)

### Resilient Monitoring

The collector implements:

- HTTP request timeouts
- Connection exception handling
- Service-specific check intervals
- In-memory response caching
- Automatic rate-limit backoff
- Retry-After header handling
- GitHub rate-limit reset handling
- Database persistence failure isolation
- Duplicate database record prevention

Prometheus monitoring remains operational during
temporary PostgreSQL failures.

---

## 📊 Prometheus and Grafana

Prometheus collects infrastructure and service metrics
and evaluates operational alert rules.

Grafana provides a provisioned dashboard containing
13 monitoring panels.

![Grafana Dashboard](images/grafana/dashboard-final.png)

### Monitoring Panels

- CPU Usage
- Memory Usage
- Disk Usage
- Health Check Success
- Average Response Time
- Successful Checks
- Resource Usage History
- Service Response Time
- Service Status
- HTTP Status Codes
- Exporter Health
- Last Collection
- Last Service Check

### Alert Rules

| Alert | Severity |
|---|---|
| HighCPUUsage | High |
| HighMemoryUsage | High |
| HighDiskUsage | High |
| CriticalResourceUsage | Critical |
| ExporterDown | Critical |
| StaleMetrics | Critical |
| ServiceUnavailable | High |
| HighServiceLatency | Warning |
| ServiceRateLimited | Warning |
| ServiceAccessRestricted | High |

![Prometheus Targets](images/prometheus/targets-up.png)

![Prometheus Alert Rules](images/prometheus/alert-rules.png)

---

## 🚨 Alert Management

Alertmanager routes operational notifications according
to severity while delivering incident events to FastAPI.

### Discord Notification Channels

| Channel | Purpose |
|---|---|
| critical-alerts | Critical infrastructure incidents |
| high-alerts | Service failures and access restrictions |
| warning-alerts | Latency and rate-limit warnings |
| general-alerts | General operational notifications |

![Discord Integration](images/discord/server-overview.png)

### Critical Incident Detection

![Critical Alert](images/discord/critical-alert-firing.png)

### Recovery Notification

![Recovery Notification](images/discord/critical-alert-resolved.png)

Alertmanager sends both firing and resolved notifications.

---

## 🗄️ PostgreSQL Persistence

PostgreSQL stores operational records independently
from Prometheus time-series storage.

### Database Model

```mermaid
erDiagram

    MONITORED_SERVICES ||--o{ SERVICE_CHECKS : receives
    MONITORED_SERVICES o|--o{ INCIDENTS : relates_to
    INCIDENTS ||--o{ INCIDENT_HISTORY : records

    MONITORED_SERVICES {
        bigint id PK
        varchar name
        text url
        integer check_interval
        boolean is_active
    }

    INFRASTRUCTURE_METRICS {
        bigint id PK
        varchar hostname
        numeric cpu_usage
        numeric memory_usage
        numeric disk_usage
        timestamptz collected_at
    }

    SERVICE_CHECKS {
        bigint id PK
        bigint service_id FK
        varchar status
        integer http_status
        numeric response_time_ms
        timestamptz checked_at
    }

    INCIDENTS {
        bigint id PK
        bigint service_id FK
        varchar fingerprint
        varchar title
        varchar severity
        varchar status
        timestamptz started_at
        timestamptz resolved_at
    }

    INCIDENT_HISTORY {
        bigint id PK
        bigint incident_id FK
        varchar event_type
        varchar previous_status
        varchar new_status
        varchar changed_by
        timestamptz created_at
    }
```

### Database Practices

- Five relational tables
- Primary and foreign key constraints
- Parameterized SQL queries
- Transaction management
- Database indexes
- Unique constraints
- Partial unique index for active incidents
- Duplicate collection prevention
- Environment-based database credentials

---

## ⚙️ REST API

The FastAPI backend provides operational data,
incident management and Alertmanager webhook processing.

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application information |
| GET | `/health` | API and database health |
| GET | `/api/overview` | Operational overview |
| GET | `/api/infrastructure` | Infrastructure history |
| GET | `/api/infrastructure/latest` | Latest metrics |
| GET | `/api/services` | Latest service checks |
| GET | `/api/services/{id}/history` | Service history |
| GET | `/api/incidents` | Incident listing and filters |
| GET | `/api/incidents/{id}` | Incident details |
| GET | `/api/incidents/{id}/history` | Incident timeline |
| PATCH | `/api/incidents/{id}/acknowledge` | Acknowledge incident |
| POST | `/api/webhooks/alertmanager` | Receive monitoring alerts |
| GET | `/dashboard` | Operations Center |

Interactive API documentation is available through Swagger.

---

## 🔄 Incident Lifecycle Management

```mermaid
stateDiagram-v2
    [*] --> OPEN: Alert firing
    OPEN --> ACKNOWLEDGED: Operator acknowledgment
    OPEN --> RESOLVED: Automatic recovery
    ACKNOWLEDGED --> RESOLVED: Automatic recovery
    RESOLVED --> [*]
```

The backend uses alert fingerprints and start timestamps
to identify incidents and prevent duplicate notifications
from creating duplicate records.

Every lifecycle transition is recorded in the incident
history table.

![Incident Management](images/frontend/incident-management.png)

![Incident Timeline](images/frontend/incident-timeline.png)

---

## 🔬 Practical Incident Simulations

### Case 01 — Exporter Failure

The metrics exporter was intentionally stopped to simulate
a monitoring infrastructure failure.

Prometheus detected the unavailable exporter and
Alertmanager delivered the critical notification.

The incident was registered automatically in PostgreSQL,
acknowledged through the API and resolved after recovery.

| Operational Indicator | Observed Result |
|---|---|
| Incident registration delay | Approximately 11.8 seconds |
| Time to acknowledgment | Approximately 92 seconds |
| Alert duration | 135 seconds |
| Final status | RESOLVED |
| Incident history records | 3 |

These measurements represent one controlled simulation,
not historical MTTR or MTTA averages.

### Case 02 — GitHub API Rate Limit

During monitoring operations, GitHub API requests
returned HTTP 403 due to exhausted API quota.

The initial monitoring implementation classified
the response as a service availability failure.

After investigation, the monitoring engine was improved
to distinguish rate limiting from actual service failures.

Corrective actions:

- Increased GitHub API check interval
- Implemented service-specific caching
- Implemented automatic backoff
- Added rate-limit response classification
- Added dedicated Prometheus alert rules
- Updated Grafana service status visualization

![Rate Limit Alert](images/discord/warning-rate-limit-firing.png)

### Case 03 — PostgreSQL Failure

PostgreSQL was intentionally stopped while the
metrics exporter remained active.

The collector detected the persistence failure
without interrupting Prometheus monitoring.

After PostgreSQL recovery, automatic persistence
resumed without restarting the exporter.

Historical records missed during the outage are
not automatically backfilled.

### Case 04 — Frontend Incident Workflow

A new exporter failure was simulated to validate
incident management through the Operations Center.

The incident was subsequently resolved following
exporter recovery.

---

## 🧪 Testing and Continuous Integration

The project includes 17 automated unit tests covering:

- Resource severity classification
- HTTP service health classification
- Connection failures
- Request timeouts
- API rate limiting
- Response caching
- Cache expiration
- Retry-After handling
- Rate-limit reset backoff

GitHub Actions automatically validates:

- Python dependency installation
- Python syntax
- Automated unit tests
- FastAPI application import
- JavaScript syntax
- Grafana dashboard JSON
- Docker Compose configuration
- Prometheus configuration
- Prometheus alert rules

### Validation Results

| Validation | Result |
|---|---|
| Automated unit tests | 17/17 passed |
| Backend compilation | Passed |
| Database connectivity | Passed |
| Duplicate persistence prevention | Passed |
| Database recovery simulation | Passed |
| Alertmanager configuration | Passed |
| Incident lifecycle integration | Passed |
| Duplicate webhook handling | Passed |
| Frontend data integration | Passed |
| Automatic GitHub Actions execution | Passed |
| Manual GitHub Actions execution | Passed |

Backend and frontend functional validations were
performed manually.

The current workflow implements continuous integration,
not automated deployment.

[View GitHub Actions](https://github.com/regezxs/ops-guard-it-monitoring/actions)

---

## 📁 Project Structure

```text
ops-guard-it-monitoring/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   │   ├── incidents.py
│   │   │   ├── infrastructure.py
│   │   │   ├── overview.py
│   │   │   ├── services.py
│   │   │   └── webhooks.py
│   │   ├── database.py
│   │   ├── main.py
│   │   └── schemas.py
│   └── requirements.txt
│
├── collector/
│   ├── alert_rules.py
│   ├── database.py
│   ├── metrics_exporter.py
│   ├── monitor.py
│   ├── service_monitor.py
│   ├── system_metrics.py
│   └── requirements.txt
│
├── database/
│   ├── 00_create_schema.sql
│   ├── 01_create_tables.sql
│   ├── 02_seed_data.sql
│   └── 03_create_indexes.sql
│
├── frontend/
│   ├── css/
│   ├── js/
│   └── index.html
│
├── monitoring/
│   ├── alertmanager/
│   ├── grafana/
│   └── prometheus/
│
├── docs/
├── images/
├── tests/
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

---

## 💻 Installation and Execution

### Prerequisites

- Linux or WSL2
- Python 3.14
- Git
- Docker Engine
- Docker Compose v2
- Discord webhooks for notification integration

### 1. Clone the Repository

```bash
git clone https://github.com/regezxs/ops-guard-it-monitoring.git

cd ops-guard-it-monitoring
```

### 2. Create the Virtual Environment

```bash
python3 -m venv .venv

source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r collector/requirements.txt

pip install -r backend/requirements.txt
```

### 4. Configure Environment Variables

```bash
cp .env.example .env
```

Edit the local `.env` file and configure the
PostgreSQL credentials.

Replace the example password with a strong password.

### 5. Configure Discord Webhooks

Create the local secrets directory:

```bash
mkdir -p monitoring/alertmanager/secrets
```

Create the following files:

```text
monitoring/alertmanager/secrets/
├── critical.txt
├── high.txt
├── warning.txt
└── general.txt
```

Each file must contain the corresponding Discord
webhook URL.

Ensure the files are readable by the Alertmanager
container while protecting them from unnecessary access.

Never commit webhook URLs or database credentials.

### 6. Start the Infrastructure

```bash
sudo docker compose up -d
```

Check container status:

```bash
sudo docker compose ps
```

### 7. Start the Metrics Exporter

In a dedicated terminal:

```bash
source .venv/bin/activate

python collector/metrics_exporter.py
```

### 8. Start the FastAPI Backend

In another terminal:

```bash
source .venv/bin/activate

python -m uvicorn backend.app.main:app \
    --host 127.0.0.1 \
    --port 8000
```

### 9. Access the Operations Center

Open the following local addresses:

| Application | Address |
|---|---|
| OpsGuard Operations Center | http://localhost:8000/dashboard |
| Swagger Documentation | http://localhost:8000/docs |
| API Health | http://localhost:8000/health |
| Metrics Exporter | http://localhost:8001/metrics |
| Grafana | http://localhost:3000 |
| Prometheus | http://localhost:9090 |
| Alertmanager | http://localhost:9093 |

Grafana dashboard and datasource provisioning are
included in the repository.

For a fresh local Grafana installation, use its
initial administrator credentials and change the password.

### 10. Run Automated Tests

```bash
python -m unittest discover -s tests -v
```

### Stop the Environment

Stop the Python processes with Ctrl+C.

```bash
sudo docker compose down
```

Named Docker volumes preserve persistent data.

---

## 📚 Technical Documentation

| Document | Description |
|---|---|
| [Monitoring and Incident Response](docs/monitoring-and-incident-response.md) | Prometheus, Grafana and controlled incident simulation |
| [Alerting and Rate Limit Incident](docs/alerting-and-rate-limit-incident.md) | Discord integration and API rate-limit investigation |
| [Database and Persistence](docs/database-and-persistence.md) | PostgreSQL architecture and resilience |
| [Backend and Incident Management](docs/backend-and-incident-management.md) | REST API, webhooks and incident lifecycle |
| [Frontend Operations Center](docs/frontend-operations-center.md) | Dashboard implementation and operational interface |

---

## 🔐 Security and Project Limitations

OpsGuard is designed as a local portfolio and
development environment.

Implemented security practices include:

- Environment-based credentials
- Git-ignored secret files
- Parameterized database queries
- Local loopback service bindings
- Restricted GitHub Actions permissions
- Separation of configuration and sensitive values

Current limitations:

- Infrastructure metrics represent the WSL environment,
  not the entire Windows host.
- Authentication and role-based authorization are not implemented.
- Alertmanager webhooks are not authenticated.
- Operator identity is supplied by the API client.
- Service checks represent availability from the collector's perspective.
- In-memory caching is reset when the collector restarts.
- Historical data missed during database outages is not backfilled.
- Complete out-of-order event reconciliation is not implemented.
- Automated backend and browser integration tests are not implemented.
- Automated deployment and production hardening are outside the current scope.

---

## 🎯 Technical Competencies Demonstrated

- IT Infrastructure Monitoring
- Observability and Operational Metrics
- Incident Detection and Response
- Troubleshooting and Root Cause Analysis
- API Integration and Webhooks
- REST API Development
- Linux and WSL Administration
- Docker Container Management
- Relational Database Design
- SQL and Data Persistence
- Resilience and Exception Handling
- Frontend Development
- Automated Testing
- Continuous Integration
- Technical Documentation
- Git and Version Control

---

## 👩‍💻 Author

### Letícia Valentim Reges

Systems Analysis and Development Student

Interested in IT Operations, Infrastructure,
Systems Integration, Data Analytics and Software Development.

[GitHub Profile](https://github.com/regezxs)

---

<div align="center">

### Built with curiosity, persistence and a passion for technology.

**OpsGuard — IT Operations & Monitoring**

Monitor intelligently. Respond effectively. Improve continuously.

⭐ If you find this project interesting, consider starring the repository.

</div>
