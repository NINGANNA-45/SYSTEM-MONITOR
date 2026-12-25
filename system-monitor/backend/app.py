"""Flask web application providing system monitoring APIs and dashboard UI."""

from __future__ import annotations

import os
from datetime import datetime, timezone

from flask import Flask, jsonify, send_from_directory

from monitor import THRESHOLDS, evaluate_alerts, get_system_metrics

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "frontend"))


def create_app() -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(
        __name__,
        static_folder=FRONTEND_DIR,
        static_url_path="",
    )

    @app.route("/")
    def index():
        """Serve the monitoring dashboard."""
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.route("/api/health", methods=["GET"])
    def health():
        """Health check endpoint confirming the backend service is running."""
        return (
            jsonify(
                {
                    "status": "healthy",
                    "service": "system-monitoring-backend",
                    "timestamp": datetime.now(tz=timezone.utc).isoformat(),
                }
            ),
            200,
        )

    @app.route("/api/metrics", methods=["GET"])
    def metrics():
        """Return real-time system performance and OS metrics."""
        try:
            data = get_system_metrics()
            return jsonify(data), 200
        except Exception as exc:
            return (
                jsonify(
                    {
                        "error": "Failed to collect system metrics",
                        "details": str(exc),
                    }
                ),
                500,
            )

    @app.route("/api/alerts", methods=["GET"])
    def alerts():
        """Return currently active threshold-based alerts."""
        try:
            current_metrics = get_system_metrics()
            active_alerts = evaluate_alerts(current_metrics)
            return (
                jsonify(
                    {
                        "status": "alert" if active_alerts else "ok",
                        "count": len(active_alerts),
                        "alerts": active_alerts,
                        "thresholds": THRESHOLDS,
                        "timestamp": current_metrics["timestamp"],
                    }
                ),
                200,
            )
        except Exception as exc:
            return (
                jsonify(
                    {
                        "error": "Failed to evaluate system alerts",
                        "details": str(exc),
                    }
                ),
                500,
            )

    @app.errorhandler(404)
    def not_found(error):
        """Return clean JSON error for unknown API routes."""
        return jsonify({"error": "Endpoint not found", "details": str(error)}), 404

    @app.errorhandler(500)
    def internal_error(error):
        """Return clean JSON error for unhandled internal errors."""
        return jsonify({"error": "Internal application error", "details": str(error)}), 500

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
