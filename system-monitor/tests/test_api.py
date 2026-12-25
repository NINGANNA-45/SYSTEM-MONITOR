"""Automated tests for the System Monitoring System backend and alert logic."""

import os
import sys

import pytest

# Ensure the backend directory is importable regardless of where pytest is invoked
BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app import create_app  # noqa: E402
from monitor import evaluate_alerts  # noqa: E402


@pytest.fixture
def client():
    """Provide a Flask test client for endpoint verification."""
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_dashboard_page_loads(client):
    """Verify the root route serves the HTML dashboard."""
    response = client.get("/")
    assert response.status_code == 200
    assert b"System Monitoring Dashboard" in response.data


def test_health_endpoint(client):
    """Verify GET /api/health returns HTTP 200 and healthy status."""
    response = client.get("/api/health")
    assert response.status_code == 200

    data = response.get_json()
    assert isinstance(data, dict)
    assert data["status"] == "healthy"
    assert data["service"] == "system-monitoring-backend"
    assert "timestamp" in data


def test_metrics_endpoint(client):
    """Verify GET /api/metrics returns valid JSON with CPU, memory, and disk metrics."""
    response = client.get("/api/metrics")
    assert response.status_code == 200

    data = response.get_json()
    assert isinstance(data, dict)
    assert data["status"] == "online"

    # Required top-level sections
    for section in ("cpu", "memory", "disk", "network", "uptime", "system"):
        assert section in data

    # CPU checks
    assert 0.0 <= data["cpu"]["percent"] <= 100.0
    assert data["cpu"]["cores_logical"] >= 1

    # Memory checks
    assert 0.0 <= data["memory"]["percent"] <= 100.0
    assert data["memory"]["total_gb"] > 0

    # Disk checks
    assert 0.0 <= data["disk"]["percent"] <= 100.0
    assert data["disk"]["total_gb"] > 0

    # Uptime & network checks
    assert data["uptime"]["seconds"] >= 0
    assert data["network"]["bytes_sent"] >= 0
    assert data["network"]["bytes_recv"] >= 0


def test_alerts_endpoint(client):
    """Verify GET /api/alerts returns valid JSON structure."""
    response = client.get("/api/alerts")
    assert response.status_code == 200

    data = response.get_json()
    assert isinstance(data, dict)
    assert data["status"] in ("ok", "alert")
    assert isinstance(data["alerts"], list)
    assert data["count"] == len(data["alerts"])
    assert "thresholds" in data


def test_evaluate_alerts_thresholds():
    """Verify threshold alert rules trigger Warning and Critical alerts accurately."""
    normal_metrics = {
        "timestamp": "2026-01-01T00:00:00+00:00",
        "cpu": {"percent": 25.0},
        "memory": {"percent": 50.0},
        "disk": {"percent": 60.0},
    }
    assert evaluate_alerts(normal_metrics) == []

    high_metrics = {
        "timestamp": "2026-01-01T00:00:00+00:00",
        "cpu": {"percent": 85.5},
        "memory": {"percent": 90.0},
        "disk": {"percent": 95.2},
    }
    alerts = evaluate_alerts(high_metrics)
    assert len(alerts) == 3

    severities = {alert["metric"]: alert["severity"] for alert in alerts}
    assert severities["CPU"] == "warning"
    assert severities["Memory"] == "warning"
    assert severities["Disk"] == "critical"
