
SET search_path TO opsguard, public;

-- Monitored external services
CREATE TABLE IF NOT EXISTS monitored_services (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    url TEXT NOT NULL,
    check_interval INTEGER NOT NULL DEFAULT 30,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CHECK (check_interval > 0)
);

-- Infrastructure metrics history
CREATE TABLE IF NOT EXISTS infrastructure_metrics (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    hostname VARCHAR(150) NOT NULL,
    cpu_usage NUMERIC(5,2) NOT NULL,
    memory_usage NUMERIC(5,2) NOT NULL,
    disk_usage NUMERIC(5,2) NOT NULL,
    collected_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CHECK (cpu_usage BETWEEN 0 AND 100),
    CHECK (memory_usage BETWEEN 0 AND 100),
    CHECK (disk_usage BETWEEN 0 AND 100),

    UNIQUE (hostname, collected_at)
);

-- External service checks
CREATE TABLE IF NOT EXISTS service_checks (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    service_id BIGINT NOT NULL,
    status VARCHAR(20) NOT NULL,
    http_status INTEGER,
    response_time_ms NUMERIC(12,2),
    error_message TEXT,
    checked_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (service_id)
        REFERENCES monitored_services(id),

    CHECK (
        status IN (
            'UP',
            'DEGRADED',
            'RATE_LIMITED',
            'RESTRICTED',
            'DOWN',
            'UNKNOWN'
        )
    ),

    CHECK (http_status BETWEEN 100 AND 599),
    CHECK (response_time_ms >= 0),

    UNIQUE (service_id, checked_at)
);

-- Operational incidents
CREATE TABLE IF NOT EXISTS incidents (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    service_id BIGINT,
    fingerprint VARCHAR(128),
    title VARCHAR(200) NOT NULL,
    description TEXT,
    severity VARCHAR(20) NOT NULL,
    category VARCHAR(50) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'OPEN',
    source VARCHAR(50) NOT NULL DEFAULT 'alertmanager',
    started_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMPTZ,

    FOREIGN KEY (service_id)
        REFERENCES monitored_services(id),

    CHECK (
        severity IN (
            'info',
            'warning',
            'high',
            'critical'
        )
    ),

    CHECK (
        status IN (
            'OPEN',
            'ACKNOWLEDGED',
            'RESOLVED'
        )
    ),

    CHECK (
        resolved_at IS NULL
        OR resolved_at >= started_at
    ),

    CHECK (
        (status = 'RESOLVED' AND resolved_at IS NOT NULL)
        OR
        (status <> 'RESOLVED' AND resolved_at IS NULL)
    )
);

-- Incident audit history
CREATE TABLE IF NOT EXISTS incident_history (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    incident_id BIGINT NOT NULL,
    event_type VARCHAR(30) NOT NULL,
    previous_status VARCHAR(20),
    new_status VARCHAR(20),
    description TEXT,
    changed_by VARCHAR(100) NOT NULL DEFAULT 'system',
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (incident_id)
        REFERENCES incidents(id),

    CHECK (
        event_type IN (
            'CREATED',
            'ACKNOWLEDGED',
            'STATUS_CHANGED',
            'RESOLVED',
            'COMMENT'
        )
    )
);
