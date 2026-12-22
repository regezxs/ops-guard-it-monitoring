
# OpsGuard Operations Center

## Overview

The OpsGuard Operations Center is a responsive web
interface for infrastructure monitoring, service health
analysis and incident management.

The frontend consumes real operational data through
the FastAPI backend.

## Technology Stack

- HTML5
- CSS3
- Vanilla JavaScript
- Canvas API
- Fetch API
- FastAPI StaticFiles
- REST API

No external frontend frameworks or chart libraries
are required.

## Implemented Features

- Responsive dark-themed interface
- Operational overview with six KPI cards
- CPU, memory and disk utilization
- Historical infrastructure charts
- External service monitoring
- HTTP status and response time visualization
- Incident management and severity filters
- Incident details and event timeline
- Operator acknowledgment workflow
- Automatic refresh every 15 seconds
- Manual dashboard refresh
- Stale infrastructure data detection
- API error handling
- Direct access to monitoring tools

## Dashboard Preview

### Operational Overview

![Operational Overview](../images/frontend/dashboard-overview.png)

### Infrastructure Monitoring

![Infrastructure Monitoring](../images/frontend/infrastructure-monitoring.png)

### Service Monitoring

![Service Monitoring](../images/frontend/service-monitoring.png)

### Incident Management

![Incident Management](../images/frontend/incident-management.png)

### Incident Timeline

![Incident Timeline](../images/frontend/incident-timeline.png)

## Incident Workflow

1. The metrics exporter is intentionally stopped.
2. Prometheus detects the monitoring failure.
3. Alertmanager sends notifications to Discord and FastAPI.
4. The backend registers the incident in PostgreSQL.
5. The frontend displays the open incident.
6. The operator acknowledges the incident.
7. The metrics exporter is restored.
8. Alertmanager reports the recovery.
9. The backend updates the incident to RESOLVED.
10. The frontend displays the updated status and timeline.

## Data Integration

The frontend communicates with the backend using
same-origin HTTP requests.

Infrastructure history is rendered using the native
Canvas API.

Operational information is retrieved from PostgreSQL
through the FastAPI endpoints.

## Access

Start the required monitoring services, collector
and FastAPI backend.

Open:

http://localhost:8000/dashboard

## Security and Limitations

- Designed for a local portfolio environment.
- Authentication and authorization are not implemented.
- Operator identity is provided by the user.
- Infrastructure metrics represent the WSL environment.
- Historical data may become stale when collection stops.
- Automatic refresh uses HTTP polling.
- Frontend validation is performed manually.

## Next Steps

- GitHub Actions continuous integration.
- Final project documentation.
- Portfolio publication.
