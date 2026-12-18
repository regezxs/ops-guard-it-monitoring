def classify_usage(usage_percent):
    if usage_percent >= 95:
        return "CRITICAL"

    if usage_percent >= 85:
        return "HIGH"

    if usage_percent >= 70:
        return "WARNING"

    return "NORMAL"


def evaluate_metrics(metrics):
    alerts = []

    for resource in ("cpu", "memory", "disk"):
        usage = metrics[resource]["usage_percent"]
        severity = classify_usage(usage)

        alerts.append({
            "resource": resource,
            "usage_percent": usage,
            "severity": severity
        })

    return alerts
