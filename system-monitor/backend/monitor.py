"""System metrics collection and threshold alert evaluation using psutil."""

from __future__ import annotations

import os
import platform
import socket
import time
from datetime import datetime, timezone
from typing import Any

import psutil

# Threshold rules for the alert system
THRESHOLDS = {
    "cpu_warning": 80.0,
    "memory_warning": 85.0,
    "disk_critical": 90.0,
}


def _bytes_to_gb(num_bytes: int | float) -> float:
    """Convert bytes to gigabytes rounded to 2 decimal places."""
    return round(num_bytes / (1024 ** 3), 2)


def _bytes_to_mb(num_bytes: int | float) -> float:
    """Convert bytes to megabytes rounded to 2 decimal places."""
    return round(num_bytes / (1024 ** 2), 2)


def _format_uptime(seconds: int) -> str:
    """Format uptime seconds into a human-readable string."""
    days, remainder = divmod(max(0, seconds), 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, secs = divmod(remainder, 60)

    parts = []
    if days > 0:
        parts.append(f"{days}d")
    if hours > 0 or days > 0:
        parts.append(f"{hours}h")
    if minutes > 0 or hours > 0 or days > 0:
        parts.append(f"{minutes}m")
    parts.append(f"{secs}s")
    return " ".join(parts)


def get_system_metrics() -> dict[str, Any]:
    """Collect real-time system metrics using psutil and platform utilities."""
    # Sample CPU usage over a short interval so the first request returns an accurate value
    cpu_percent = round(psutil.cpu_percent(interval=0.2), 1)
    cpu_cores_logical = psutil.cpu_count(logical=True) or 1
    cpu_cores_physical = psutil.cpu_count(logical=False) or cpu_cores_logical

    memory = psutil.virtual_memory()
    disk_root = os.path.abspath(os.sep)
    disk = psutil.disk_usage(disk_root)
    net = psutil.net_io_counters()

    boot_timestamp = psutil.boot_time()
    uptime_seconds = max(0, int(time.time() - boot_timestamp))
    boot_iso = datetime.fromtimestamp(boot_timestamp, tz=timezone.utc).isoformat()
    now_iso = datetime.now(tz=timezone.utc).isoformat()

    return {
        "status": "online",
        "timestamp": now_iso,
        "cpu": {
            "percent": cpu_percent,
            "cores_logical": cpu_cores_logical,
            "cores_physical": cpu_cores_physical,
        },
        "memory": {
            "total_bytes": memory.total,
            "used_bytes": memory.used,
            "available_bytes": memory.available,
            "total_gb": _bytes_to_gb(memory.total),
            "used_gb": _bytes_to_gb(memory.used),
            "available_gb": _bytes_to_gb(memory.available),
            "percent": round(memory.percent, 1),
        },
        "disk": {
            "path": disk_root,
            "total_bytes": disk.total,
            "used_bytes": disk.used,
            "free_bytes": disk.free,
            "total_gb": _bytes_to_gb(disk.total),
            "used_gb": _bytes_to_gb(disk.used),
            "free_gb": _bytes_to_gb(disk.free),
            "percent": round(disk.percent, 1),
        },
        "network": {
            "bytes_sent": net.bytes_sent,
            "bytes_recv": net.bytes_recv,
            "mb_sent": _bytes_to_mb(net.bytes_sent),
            "mb_recv": _bytes_to_mb(net.bytes_recv),
            "packets_sent": net.packets_sent,
            "packets_recv": net.packets_recv,
        },
        "uptime": {
            "seconds": uptime_seconds,
            "formatted": _format_uptime(uptime_seconds),
            "boot_time": boot_iso,
        },
        "system": {
            "hostname": socket.gethostname(),
            "os": platform.system(),
            "os_release": platform.release(),
            "architecture": platform.machine(),
            "python_version": platform.python_version(),
        },
    }


def evaluate_alerts(metrics: dict[str, Any]) -> list[dict[str, Any]]:
    """Evaluate threshold-based alerts from a metrics snapshot."""
    alerts: list[dict[str, Any]] = []
    timestamp = metrics.get("timestamp") or datetime.now(tz=timezone.utc).isoformat()

    cpu_percent = float(metrics["cpu"]["percent"])
    if cpu_percent > THRESHOLDS["cpu_warning"]:
        alerts.append(
            {
                "id": "cpu_high",
                "metric": "CPU",
                "severity": "warning",
                "value": cpu_percent,
                "threshold": THRESHOLDS["cpu_warning"],
                "message": (
                    f"High CPU usage detected: {cpu_percent}% "
                    f"(threshold: > {THRESHOLDS['cpu_warning']}%)"
                ),
                "timestamp": timestamp,
            }
        )

    memory_percent = float(metrics["memory"]["percent"])
    if memory_percent > THRESHOLDS["memory_warning"]:
        alerts.append(
            {
                "id": "memory_high",
                "metric": "Memory",
                "severity": "warning",
                "value": memory_percent,
                "threshold": THRESHOLDS["memory_warning"],
                "message": (
                    f"High Memory usage detected: {memory_percent}% "
                    f"(threshold: > {THRESHOLDS['memory_warning']}%)"
                ),
                "timestamp": timestamp,
            }
        )

    disk_percent = float(metrics["disk"]["percent"])
    if disk_percent > THRESHOLDS["disk_critical"]:
        alerts.append(
            {
                "id": "disk_critical",
                "metric": "Disk",
                "severity": "critical",
                "value": disk_percent,
                "threshold": THRESHOLDS["disk_critical"],
                "message": (
                    f"Critical Disk usage detected: {disk_percent}% "
                    f"(threshold: > {THRESHOLDS['disk_critical']}%)"
                ),
                "timestamp": timestamp,
            }
        )

    return alerts
