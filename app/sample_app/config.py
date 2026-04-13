"""
Configuration helper for the sample app.

All config values are loaded from environment variables so this project works well
with systemd (Environment=...) and container platforms too.
"""

from __future__ import annotations

from dataclasses import dataclass
import os


def _env_bool(name: str, default: bool = False) -> bool:
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "y", "on")


@dataclass(frozen=True)
class AppConfig:
    # App identity (helps in logs/responses)
    service_name: str = "sample-app"

    # Logging to file is used so the CloudWatch Agent can ship the log file.
    log_dir: str = "/var/log/sample-app"
    log_file_name: str = "app.log"
    log_level: str = "INFO"

    # When running behind Nginx, enable forwarded headers handling.
    trust_proxy_headers: bool = False

    @staticmethod
    def from_env() -> "AppConfig":
        return AppConfig(
            service_name=os.environ.get("SERVICE_NAME", "sample-app"),
            log_dir=os.environ.get("APP_LOG_DIR", "/var/log/sample-app"),
            log_file_name=os.environ.get("APP_LOG_FILE", "app.log"),
            log_level=os.environ.get("LOG_LEVEL", "INFO"),
            trust_proxy_headers=_env_bool("TRUST_PROXY_HEADERS", default=False),
        )

    def to_safe_dict(self) -> dict:
        # Keep out secrets (none are used in this demo project).
        return {
            "service_name": self.service_name,
            "log_dir": self.log_dir,
            "log_file_name": self.log_file_name,
            "log_level": self.log_level,
            "trust_proxy_headers": self.trust_proxy_headers,
        }

