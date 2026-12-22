
# Database and Persistent Monitoring

## Overview

OpsGuard uses PostgreSQL as its operational persistence layer,
complementing Prometheus time-series monitoring with structured
historical records.

The database supports infrastructure metrics, service health
checks, incident management, and incident history.

## Technology Stack

- PostgreSQL 17
- Docker Compose
- Python
- Psycopg 3
- Python-dotenv
- SQL

## Database Architecture

Database: opsguard_db
Schema: opsguard

### Tables

| Table | Responsibility |
|---|---|
| monitored_services | Service registration and configuration |
| infrastructure_metrics | Historical CPU, memory and disk usage |
| service_checks | Service status, latency and HTTP responses |
| incidents | Incident lifecycle management |
| incident_history | Incident audit trail |

The incident tables are prepared for future backend integration.

## Database Initialization

The PostgreSQL container automatically executes the following
scripts when initializing a new database volume:

- 00_create_schema.sql
- 01_create_tables.sql
- 02_seed_data.sql
- 03_create_indexes.sql

Initialization creates five tables, three monitored services,
and nine explicitly defined indexes.

PostgreSQL also creates indexes for primary keys and unique
constraints, resulting in seventeen indexes.

## Python Integration

The collector/database.py module provides:

- Database connection management
- Environment-based configuration
- Parameterized SQL queries
- Infrastructure metrics persistence
- Service health check persistence
- Transaction management
- Exception handling
- Duplicate prevention

## Automatic Persistence

The metrics exporter collects infrastructure metrics and
service health checks once per monitoring cycle.

The same collection is used to:

1. Update Prometheus metrics.
2. Persist infrastructure metrics in PostgreSQL.
3. Persist service health check results.
4. Update the database persistence status metric.

The configured collection interval is thirty seconds,
excluding collection and processing time.

Service-specific intervals and caching remain active.

## Duplicate Prevention

Unique constraints prevent duplicate records based on:

- Hostname and collection timestamp.
- Service identifier and check timestamp.

INSERT statements use ON CONFLICT DO NOTHING.

A validation test persisted the same collection twice and
confirmed that only one record per unique collection was stored.

Result: PASSED.

## Database Persistence Metric

Metric:

opsguard_database_persistence_success

Values:

- 1: Last persistence attempt succeeded.
- 0: Last persistence attempt failed or has not completed.

This metric is exposed through the Prometheus exporter.

## Resilience and Recovery

A controlled database outage was simulated by stopping the
PostgreSQL container while the exporter remained running.

Observed results:

1. PostgreSQL became unavailable.
2. Persistence failures were detected.
3. The persistence metric changed from 1 to 0.
4. The exporter remained accessible.
5. PostgreSQL was restarted.
6. Database connectivity recovered automatically.
7. The persistence metric returned to 1.
8. New infrastructure records were stored successfully.

No manual exporter restart was required.

Result: PASSED.

## Validation Results

| Validation | Result |
|---|---|
| Database initialization | PASSED |
| Schema and table verification | PASSED |
| Index verification | PASSED |
| Python database connection | PASSED |
| Manual persistence | PASSED |
| Automatic persistence | PASSED |
| Duplicate prevention | PASSED |
| Database outage handling | PASSED |
| Automatic recovery | PASSED |
| Existing automated tests | 17/17 PASSED |

## Security

Database credentials are loaded from a local .env file.

The .env file is excluded from version control.

An .env.example file provides configuration placeholders.

The PostgreSQL host port is bound to 127.0.0.1.

Parameterized queries are used to avoid unsafe SQL construction.

## Current Limitations

- Monitoring metrics represent the WSL environment.
- Failed database writes are not stored in a durable retry queue.
- Historical records may be missing during database outages.
- Database operations are synchronous and may delay collection.
- Incident tables are not yet integrated with Alertmanager.
- Database retention and backup policies are not yet implemented.
- The current database account is intended for local development.

## Next Steps

- Implement the FastAPI backend.
- Expose historical infrastructure metrics.
- Expose service health check history.
- Implement incident management endpoints.
- Integrate Alertmanager incident events.
- Develop the operations management frontend.
