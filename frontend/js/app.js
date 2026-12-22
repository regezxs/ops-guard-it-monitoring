
"use strict";

const REFRESH_INTERVAL = 15000;
const STALE_THRESHOLD = 120;

const $ = (id) => document.getElementById(id);

let infrastructureHistory = [];
let refreshing = false;
let incidentRequestId = 0;

/* API CLIENT */

async function apiRequest(endpoint, options = {}) {
    const response = await fetch(endpoint, {
        ...options,
        cache: "no-store",
        headers: {
            "Content-Type": "application/json",
            ...options.headers
        }
    });

    if (!response.ok) {
        let message = `HTTP ${response.status}`;

        try {
            const error = await response.json();

            if (typeof error.detail === "string") {
                message = error.detail;
            }
        } catch {
            // Keep HTTP status as fallback.
        }

        throw new Error(message);
    }

    return response.json();
}

/* FORMATTING */

function formatNumber(value, decimals = 1) {
    if (value === null || value === undefined) {
        return "--";
    }

    const number = Number(value);

    return Number.isFinite(number)
        ? number.toFixed(decimals)
        : "--";
}

function formatDate(value) {
    if (!value) return "--";

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) return "--";

    return date.toLocaleString("pt-BR", {
        timeZone: "America/Sao_Paulo"
    });
}

function setText(id, value) {
    $(id).textContent = value;
}

function setBadge(element, status) {
    const normalized = String(status || "UNKNOWN")
        .toLowerCase()
        .replaceAll("_", "-")
        .replaceAll(" ", "-");

    element.className = `status-badge status-${normalized}`;
    element.textContent = status || "UNKNOWN";
}

function createBadge(status) {
    const badge = document.createElement("span");
    setBadge(badge, status);
    return badge;
}

function showError(message) {
    $("error-banner").textContent = message;
    $("error-banner").hidden = false;
}

function clearError() {
    $("error-banner").hidden = true;
}

function createCell(value) {
    const cell = document.createElement("td");

    if (value instanceof Node) {
        cell.appendChild(value);
    } else {
        cell.textContent = value ?? "--";
    }

    return cell;
}

function showEmptyTable(table, message, columns) {
    const row = document.createElement("tr");
    const cell = createCell(message);

    cell.colSpan = columns;
    row.appendChild(cell);
    table.replaceChildren(row);
}

/* OPERATIONAL OVERVIEW */

function renderOverview(data) {
    const infrastructure = data.infrastructure || {};
    const services = data.services || {};
    const incidents = data.incidents || {};

    setText(
        "cpu-value",
        `${formatNumber(infrastructure.cpu_usage)}%`
    );

    setText(
        "memory-value",
        `${formatNumber(infrastructure.memory_usage)}%`
    );

    setText(
        "disk-value",
        `${formatNumber(infrastructure.disk_usage)}%`
    );

    $("cpu-progress").value =
        Number(infrastructure.cpu_usage) || 0;

    $("memory-progress").value =
        Number(infrastructure.memory_usage) || 0;

    $("disk-progress").value =
        Number(infrastructure.disk_usage) || 0;

    setText(
        "hostname",
        `Host: ${infrastructure.hostname || "--"}`
    );

    setText(
        "health-value",
        `${formatNumber(services.health_check_success_percent)}%`
    );

    const successful =
        Number(services.services_up || 0) +
        Number(services.services_degraded || 0);

    setText(
        "services-summary",
        `${successful}/${services.total_services ?? 0} successful checks`
    );

    setText(
        "latency-value",
        `${formatNumber(services.average_response_time_ms, 2)} ms`
    );

    const active =
        Number(incidents.open_incidents || 0) +
        Number(incidents.acknowledged_incidents || 0);

    setText("active-incidents", active);

    setText(
        "critical-incidents",
        `${incidents.critical_active_incidents ?? 0} critical incidents`
    );

    setText("total-incidents", incidents.total_incidents ?? 0);
    setText("open-incidents", incidents.open_incidents ?? 0);

    setText(
        "acknowledged-incidents",
        incidents.acknowledged_incidents ?? 0
    );

    setText(
        "resolved-incidents",
        incidents.resolved_incidents ?? 0
    );

    return updateCollectionStatus(infrastructure.collected_at);
}

/* DATA FRESHNESS */

function updateCollectionStatus(timestamp) {
    if (!timestamp) {
        setText("collection-status", "No infrastructure data available");
        return false;
    }

    const age = Math.max(
        0,
        Math.floor((Date.now() - new Date(timestamp).getTime()) / 1000)
    );

    if (!Number.isFinite(age)) {
        setText("collection-status", "Invalid collection timestamp");
        return false;
    }

    const stale = age >= STALE_THRESHOLD;

    setText(
        "collection-status",
        stale
            ? `STALE DATA — Last collection ${age}s ago`
            : `Last collection ${age}s ago — ${formatDate(timestamp)}`
    );

    $("collection-status").style.color =
        stale ? "#fbbf24" : "#34d399";

    return !stale;
}

/* INFRASTRUCTURE CHART */

function renderInfrastructureChart() {
    const canvas = $("infrastructure-chart");
    const context = canvas.getContext("2d");

    const width = canvas.clientWidth;
    const height = canvas.clientHeight;

    if (!width || !height) return;

    const ratio = window.devicePixelRatio || 1;

    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);

    context.scale(ratio, ratio);
    context.clearRect(0, 0, width, height);

    const padding = {
        top: 15,
        right: 15,
        bottom: 35,
        left: 45
    };

    const chartWidth = width - padding.left - padding.right;
    const chartHeight = height - padding.top - padding.bottom;

    if (chartWidth <= 0 || chartHeight <= 0) return;

    context.font = "11px Segoe UI, sans-serif";
    context.fillStyle = "#94a3b8";

    for (let value = 0; value <= 100; value += 25) {
        const y =
            padding.top +
            chartHeight -
            (value / 100) * chartHeight;

        context.strokeStyle = "#253147";
        context.lineWidth = 1;

        context.beginPath();
        context.moveTo(padding.left, y);
        context.lineTo(width - padding.right, y);
        context.stroke();

        context.fillText(`${value}%`, 4, y + 4);
    }

    const records = [...infrastructureHistory].reverse();

    if (!records.length) {
        context.fillText(
            "No infrastructure history available",
            padding.left + 10,
            height / 2
        );
        return;
    }

    const timestamps = records.map(
        record => new Date(record.collected_at).getTime()
    );

    const first = timestamps[0];
    const last = timestamps[timestamps.length - 1];
    const duration = Math.max(last - first, 1);

    const getX = (index) => {
        if (records.length === 1) {
            return padding.left + chartWidth / 2;
        }

        return padding.left +
            ((timestamps[index] - first) / duration) * chartWidth;
    };

    const series = [
        { key: "cpu_usage", color: "#a78bfa" },
        { key: "memory_usage", color: "#60a5fa" },
        { key: "disk_usage", color: "#34d399" }
    ];

    series.forEach(({ key, color }) => {
        context.strokeStyle = color;
        context.lineWidth = 2;
        context.lineJoin = "round";

        context.beginPath();

        let drawing = false;

        records.forEach((record, index) => {
            const value = Number(record[key]);

            if (record[key] == null || !Number.isFinite(value)) {
                drawing = false;
                return;
            }

            const x = getX(index);

            const y =
                padding.top +
                chartHeight -
                (Math.max(0, Math.min(100, value)) / 100) *
                chartHeight;

            if (!drawing) {
                context.moveTo(x, y);
                drawing = true;
            } else {
                context.lineTo(x, y);
            }

            if (records.length === 1) {
                context.lineTo(x + 1, y);
            }
        });

        context.stroke();
    });

    const labelCount = Math.min(
        width < 450 ? 3 : 5,
        records.length
    );

    context.fillStyle = "#94a3b8";

    for (let i = 0; i < labelCount; i++) {
        const index = labelCount === 1
            ? 0
            : Math.round(
                i * (records.length - 1) / (labelCount - 1)
            );

        const label = new Date(
            records[index].collected_at
        ).toLocaleTimeString("pt-BR", {
            timeZone: "America/Sao_Paulo",
            hour: "2-digit",
            minute: "2-digit"
        });

        const labelWidth = context.measureText(label).width;

        const x = Math.min(
            Math.max(getX(index) - labelWidth / 2, 0),
            width - labelWidth
        );

        context.fillText(label, x, height - 8);
    }
}

/* SERVICE MONITORING */

function renderServices(services) {
    const table = $("services-table");

    if (!services.length) {
        showEmptyTable(table, "No monitored services found.", 5);
        return;
    }

    const fragment = document.createDocumentFragment();

    services.forEach(service => {
        const row = document.createElement("tr");

        const status = createBadge(service.status);

        const checkedAt = service.checked_at
            ? new Date(service.checked_at).getTime()
            : NaN;

        const age = (Date.now() - checkedAt) / 1000;

        const staleThreshold = Math.max(
            120,
            Number(service.check_interval || 30) * 3
        );

        const stale =
            !Number.isFinite(age) || age > staleThreshold;

        const lastCheck = formatDate(service.checked_at) +
            (stale ? " (STALE)" : "");

        row.append(
            createCell(service.name),
            createCell(status),
            createCell(service.http_status),
            createCell(
                service.response_time_ms == null
                    ? "--"
                    : `${formatNumber(service.response_time_ms, 2)} ms`
            ),
            createCell(lastCheck)
        );

        fragment.appendChild(row);
    });

    table.replaceChildren(fragment);
}

/* INCIDENT MANAGEMENT */

async function loadIncidents() {
    const requestId = ++incidentRequestId;
    const params = new URLSearchParams({ limit: "100" });

    const status = $("status-filter").value;
    const severity = $("severity-filter").value;

    if (status) params.set("status", status);
    if (severity) params.set("severity", severity);

    const result = await apiRequest(`/api/incidents?${params}`);

    if (requestId === incidentRequestId) {
        renderIncidents(result.data || []);
    }
}

function renderIncidents(incidents) {
    const table = $("incidents-table");

    if (!incidents.length) {
        showEmptyTable(table, "No incidents match the selected filters.", 6);
        return;
    }

    const fragment = document.createDocumentFragment();

    incidents.forEach(incident => {
        const row = document.createElement("tr");
        const actions = document.createElement("div");

        const detailsButton = document.createElement("button");

        detailsButton.type = "button";
        detailsButton.textContent = "Details";

        detailsButton.addEventListener("click", () => {
            showIncidentDetails(incident.id);
        });

        actions.appendChild(detailsButton);

        if (incident.status === "OPEN") {
            const acknowledgeButton = document.createElement("button");

            acknowledgeButton.type = "button";
            acknowledgeButton.textContent = "Acknowledge";

            acknowledgeButton.addEventListener("click", () => {
                openAcknowledgeModal(incident.id);
            });

            actions.appendChild(acknowledgeButton);
        }

        row.append(
            createCell(`#${String(incident.id).padStart(3, "0")}`),
            createCell(incident.title),
            createCell(createBadge(incident.severity.toUpperCase())),
            createCell(createBadge(incident.status)),
            createCell(formatDate(incident.started_at)),
            createCell(actions)
        );

        fragment.appendChild(row);
    });

    table.replaceChildren(fragment);
}

/* INCIDENT DETAILS AND TIMELINE */

function appendDetail(container, label, value) {
    const paragraph = document.createElement("p");
    const title = document.createElement("strong");

    title.textContent = `${label}: `;

    paragraph.append(
        title,
        document.createTextNode(String(value ?? "--"))
    );

    container.appendChild(paragraph);
}

async function showIncidentDetails(id) {
    try {
        const [incident, history] = await Promise.all([
            apiRequest(`/api/incidents/${id}`),
            apiRequest(`/api/incidents/${id}/history`)
        ]);

        const details = $("incident-details");
        const timeline = $("incident-timeline");

        details.replaceChildren();
        timeline.replaceChildren();

        appendDetail(details, "Incident", `#${incident.id}`);
        appendDetail(details, "Title", incident.title);
        appendDetail(details, "Description", incident.description);
        appendDetail(details, "Severity", incident.severity);
        appendDetail(details, "Category", incident.category);
        appendDetail(details, "Status", incident.status);
        appendDetail(details, "Source", incident.source);
        appendDetail(details, "Service", incident.service_name);
        appendDetail(details, "Started At", formatDate(incident.started_at));
        appendDetail(details, "Resolved At", formatDate(incident.resolved_at));

        const events = [...(history.data || [])].reverse();

        if (!events.length) {
            timeline.textContent = "No timeline events available.";
        }

        events.forEach(event => {
            const item = document.createElement("div");
            item.className = "timeline-event";

            const title = document.createElement("strong");
            title.textContent = event.event_type;

            const description = document.createElement("p");
            description.textContent = event.description || "";

            const transition = document.createElement("p");
            transition.textContent =
                `${event.previous_status || "INITIAL"} → ${event.new_status || "--"}`;

            const metadata = document.createElement("small");
            metadata.textContent =
                `${formatDate(event.created_at)} · ${event.changed_by}`;

            item.append(title, description, transition, metadata);
            timeline.appendChild(item);
        });

        if (!$("incident-modal").open) {
            $("incident-modal").showModal();
        }

    } catch (error) {
        showError(`Unable to load incident: ${error.message}`);
    }
}

/* ACKNOWLEDGMENT */

function openAcknowledgeModal(id) {
    $("acknowledge-form").reset();
    $("acknowledge-id").value = id;

    $("operator-description").value =
        "Incident acknowledged. Investigation initiated.";

    $("acknowledge-modal").showModal();
}

async function acknowledgeIncident(event) {
    event.preventDefault();

    const id = $("acknowledge-id").value;
    const operator = $("operator-name").value.trim();
    const description = $("operator-description").value.trim();

    if (!operator || !description) {
        alert("Please complete all required fields.");
        return;
    }

    const submitButton = event.currentTarget.querySelector(
        'button[type="submit"]'
    );

    submitButton.disabled = true;

    try {
        await apiRequest(`/api/incidents/${id}/acknowledge`, {
            method: "PATCH",
            body: JSON.stringify({
                changed_by: operator,
                description
            })
        });

        $("acknowledge-modal").close();

        await refreshDashboard();

    } catch (error) {
        alert(`Unable to acknowledge incident: ${error.message}`);

    } finally {
        submitButton.disabled = false;
    }
}

/* DASHBOARD REFRESH */

async function refreshDashboard() {
    if (refreshing) return;

    refreshing = true;
    $("refresh-button").disabled = true;

    try {
        const [health, overview, infrastructure, services] =
            await Promise.all([
                apiRequest("/health"),
                apiRequest("/api/overview"),
                apiRequest("/api/infrastructure?limit=60"),
                apiRequest("/api/services")
            ]);

        const fresh = renderOverview(overview);

        infrastructureHistory = infrastructure.data || [];

        renderInfrastructureChart();
        renderServices(services.data || []);

        await loadIncidents();

        setBadge(
            $("system-status"),
            health.status === "healthy"
                ? (fresh ? "ONLINE" : "STALE")
                : "DEGRADED"
        );

        setText(
            "last-update",
            `Updated: ${formatDate(new Date().toISOString())}`
        );

        clearError();

    } catch (error) {
        setBadge($("system-status"), "OFFLINE");

        showError(
            `Dashboard refresh failed: ${error.message}. ` +
            "Displayed data may be outdated."
        );

    } finally {
        refreshing = false;
        $("refresh-button").disabled = false;
    }
}

/* EVENT LISTENERS */

$("refresh-button").addEventListener(
    "click",
    refreshDashboard
);

["status-filter", "severity-filter"].forEach(id => {
    $(id).addEventListener("change", () => {
        loadIncidents().catch(error => {
            showError(error.message);
        });
    });
});

$("close-modal").addEventListener("click", () => {
    $("incident-modal").close();
});

$("cancel-acknowledge").addEventListener("click", () => {
    $("acknowledge-modal").close();
});

$("acknowledge-form").addEventListener(
    "submit",
    acknowledgeIncident
);

document.querySelectorAll(".nav-link").forEach(link => {
    link.addEventListener("click", () => {
        document.querySelectorAll(".nav-link").forEach(item => {
            item.classList.remove("active");
        });

        link.classList.add("active");
    });
});

window.addEventListener("resize", renderInfrastructureChart);

/* INITIALIZATION */

refreshDashboard();

setInterval(refreshDashboard, REFRESH_INTERVAL);
