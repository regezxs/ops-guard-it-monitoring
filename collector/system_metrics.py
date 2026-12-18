import psutil
import platform
import json

from datetime import datetime, timezone


def collect_system_metrics():
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    metrics = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "hostname": platform.node(),
        "operating_system": platform.system(),

        "cpu": {
            "usage_percent": psutil.cpu_percent(interval=1),
            "logical_cores": psutil.cpu_count()
        },

        "memory": {
            "total_gb": round(memory.total / 1024**3, 2),
            "used_gb": round(memory.used / 1024**3, 2),
            "available_gb": round(memory.available / 1024**3, 2),
            "usage_percent": memory.percent
        },

        "disk": {
            "total_gb": round(disk.total / 1024**3, 2),
            "used_gb": round(disk.used / 1024**3, 2),
            "free_gb": round(disk.free / 1024**3, 2),
            "usage_percent": disk.percent
        }
    }

    return metrics


if __name__ == "__main__":
    metrics = collect_system_metrics()
    print(json.dumps(metrics, indent=4))
