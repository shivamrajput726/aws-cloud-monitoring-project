"""
Application factory for the sample Flask service.

Why an app factory?
- Keeps configuration and setup logic in one place
- Makes it easier to test and scale the project structure
"""

import os

from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix

from .config import AppConfig
from .logging_config import configure_logging
from .routes import api


def create_app() -> Flask:
    """
    Create and configure the Flask app.
    """
    config = AppConfig.from_env()

    # Configure logging first so startup logs go to the right place.
    configure_logging(
        log_dir=config.log_dir,
        log_level=config.log_level,
        log_file_name=config.log_file_name,
    )

    app = Flask(__name__)

    # Flask configuration (available as app.config["..."]).
    app.config["SERVICE_NAME"] = config.service_name

    # If running behind Nginx, ProxyFix ensures Flask uses forwarded headers.
    # Set TRUST_PROXY_HEADERS=true in production when Nginx sets these headers.
    if config.trust_proxy_headers:
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

    # Register routes as a blueprint.
    app.register_blueprint(api)

    # Small startup log (useful for CloudWatch).
    app.logger.info(
        "Service started name=%s log_dir=%s trust_proxy=%s",
        config.service_name,
        config.log_dir,
        config.trust_proxy_headers,
    )

    # Optional: disable Flask's default JSON key sorting for nicer responses.
    app.json.sort_keys = False

    # If you ever need an easy config dump while learning:
    if os.environ.get("DEBUG_CONFIG", "").strip().lower() in ("1", "true", "yes"):
        app.logger.warning("DEBUG_CONFIG enabled: %s", config.to_safe_dict())

    return app

