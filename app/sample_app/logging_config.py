"""
Central logging configuration.

This project logs to:
- stdout (useful for `journalctl -u sample-app`)
- a file in /var/log/... (useful for CloudWatch Agent file collection)
"""

from __future__ import annotations

import logging
import os
from logging.handlers import RotatingFileHandler


def configure_logging(log_dir: str, log_level: str, log_file_name: str) -> None:
    """
    Configure the root logger exactly once.

    Important:
    - Flask and Gunicorn may import the app multiple times.
    - We avoid duplicating handlers by checking existing handlers.
    """
    root_logger = logging.getLogger()

    if getattr(root_logger, "_sample_app_logging_configured", False):
        return

    level = getattr(logging, log_level.upper(), logging.INFO)
    root_logger.setLevel(level)

    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, log_file_name)

    formatter = logging.Formatter(
        fmt="%(asctime)s %(levelname)s %(name)s %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S%z",
    )

    # 1) Console logs (systemd journal)
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    root_logger.addHandler(stream_handler)

    # 2) File logs (CloudWatch Agent ships this file)
    # RotatingFileHandler keeps disk usage reasonable.
    file_handler = RotatingFileHandler(
        log_path,
        maxBytes=5 * 1024 * 1024,  # 5 MB per file
        backupCount=3,  # keep last 3 rotated logs
    )
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)

    # Mark as configured to prevent duplicate handlers.
    setattr(root_logger, "_sample_app_logging_configured", True)

    logging.getLogger(__name__).info("Logging configured path=%s level=%s", log_path, log_level)

