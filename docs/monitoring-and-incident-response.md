# Monitoring and Incident Response

## Overview

OpsGuard provides infrastructure monitoring, service health checks,
metrics collection, visualization, and incident detection.

## Technology Stack

- Python
- Docker Engine
- Docker Compose
- Prometheus
- Grafana
- Linux / WSL2

## Architecture

The Python collector gathers infrastructure metrics and performs
HTTP health checks against external services.

The Prometheus exporter exposes these metrics on port 8001.
Prometheus scrapes and stores the metrics, while Grafana provides
visualization through the IT Operations Center dashboard.

## Infrastructure Monitoring

The system monitors:

- CPU utilization
- Memory utilization
- Disk utilization
- Exporter availability
- Metrics collection freshness

Infrastructure metrics represent the Linux/WSL2 environment.

## Service Monitoring

The system monitors:

- Google
- GitHub API
- JSONPlaceholder API

Health checks evaluate HTTP status codes, response times,
connection failures, and request timeouts.

## Grafana Dashboard

The IT Operations Center contains 12 monitoring panels.

![Dashboard Overview](../images/grafana/dashboard-overview.png)

## Service Health Detection

The monitoring system identifies abnormal HTTP responses.

During testing, the GitHub API returned HTTP 403 Forbidden,
reducing the service health indicator to 66.7%.

This indicates restricted access from the monitoring client,
not necessarily a global service outage.

![Service Health](../images/grafana/service-unavailable.png)

## Prometheus Targets

Prometheus monitors its own availability and the OpsGuard exporter.

![Prometheus Targets](../images/prometheus/targets-up.png)

## Alert Rules

Eight alert rules were configured:

- HighCPUUsage
- HighMemoryUsage
- HighDiskUsage
- CriticalResourceUsage
- ExporterDown
- StaleMetrics
- ServiceUnavailable
- HighServiceLatency

![Alert Rules](../images/prometheus/alert-rules.png)

## Incident Simulation

### Scenario

The metrics exporter was intentionally stopped to simulate
a monitoring component failure.

### Detection

Prometheus detected the unavailable exporter and triggered
the ExporterDown alert.

### Recovery

The exporter was restarted, metrics collection resumed,
and the alert returned to its inactive state.

### Results

- Monitoring failure successfully detected.
- Alert lifecycle validated.
- Metrics collection restored.
- Dashboard functionality preserved.

## Configuration Validation

Docker Compose configuration and all eight Prometheus alert
rules were successfully validated.

The Grafana dashboard was exported as JSON and stored
in the repository.

File-based dashboard provisioning was configured.
Grafana logs confirmed periodic dashboard file checks.
Clean-environment provisioning was successfully validated
using an isolated Grafana container on port 3001.

All 12 dashboard panels were automatically loaded,
with a functional Prometheus data source and live metrics.

The original monitoring environment was preserved
throughout the validation process.

## Future Improvements

- Alertmanager integration
- Automated incident notifications
- PostgreSQL persistence
- FastAPI integration
- Custom operations interface
- Automated CI/CD pipelines
