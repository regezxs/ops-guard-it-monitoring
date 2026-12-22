
SET search_path TO opsguard, public;

CREATE INDEX IF NOT EXISTS idx_infrastructure_collected_at
ON infrastructure_metrics (collected_at DESC);

CREATE INDEX IF NOT EXISTS idx_service_checks_service_date
ON service_checks (service_id, checked_at DESC);

CREATE INDEX IF NOT EXISTS idx_service_checks_status
ON service_checks (status);

CREATE INDEX IF NOT EXISTS idx_incidents_status
ON incidents (status);

CREATE INDEX IF NOT EXISTS idx_incidents_severity
ON incidents (severity);

CREATE INDEX IF NOT EXISTS idx_incidents_started_at
ON incidents (started_at DESC);

CREATE INDEX IF NOT EXISTS idx_incidents_service
ON incidents (service_id);

CREATE INDEX IF NOT EXISTS idx_incident_history_incident_date
ON incident_history (incident_id, created_at DESC);

CREATE UNIQUE INDEX IF NOT EXISTS idx_active_incident_fingerprint
ON incidents (fingerprint)
WHERE status IN ('OPEN', 'ACKNOWLEDGED')
AND fingerprint IS NOT NULL;
