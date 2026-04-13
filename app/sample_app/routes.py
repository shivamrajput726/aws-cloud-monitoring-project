"""
API routes for the sample service.

Kept minimal on purpose so it's beginner-friendly and easy to monitor.
"""

import time

from flask import Blueprint, current_app, jsonify, request


api = Blueprint("api", __name__)


@api.get("/")
def index():
    # Basic endpoint that generates a predictable log line and response.
    current_app.logger.info("GET /")
    return jsonify(
        {
            "service": current_app.config.get("SERVICE_NAME", "sample-app"),
            "status": "ok",
            "time": int(time.time()),
        }
    )


@api.get("/health")
def health():
    # Health checks are used by load balancers and monitoring tools.
    return jsonify({"ok": True})


@api.get("/cpu")
def cpu():
    """
    Simple CPU load generator for testing CloudWatch alarms.

    Example:
      /cpu?seconds=60

    Notes:
    - This intentionally burns CPU on the EC2 instance.
    - Use it to push CPUUtilization above your alarm threshold.
    """
    seconds_raw = request.args.get("seconds", "10")
    try:
        seconds = max(0.0, float(seconds_raw))
    except ValueError:
        return jsonify({"error": "seconds must be a number"}), 400

    current_app.logger.warning("CPU test started seconds=%s", seconds)

    end = time.time() + seconds
    value = 0
    while time.time() < end:
        # Tiny computation inside a tight loop to keep CPU busy.
        value = (value + 1) % 1000003

    current_app.logger.warning("CPU test finished seconds=%s value=%s", seconds, value)
    return jsonify({"ok": True, "seconds": seconds})

