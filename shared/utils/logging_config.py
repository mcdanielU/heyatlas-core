"""
Structured logging configuration for all services.

Adds per-request correlation IDs so you can trace a single request
across gateway → trip-service → booking-service in Loki.
"""

import logging
import sys
import json
import uuid
from contextvars import ContextVar
from datetime import datetime, timezone
from typing import Optional

# Thread/async-safe context variable — set once per request in middleware
request_id_var: ContextVar[str] = ContextVar("request_id", default="")


def get_request_id() -> str:
    return request_id_var.get("")


def set_request_id(rid: Optional[str] = None) -> str:
    rid = rid or str(uuid.uuid4())
    request_id_var.set(rid)
    return rid


class JSONFormatter(logging.Formatter):
    """Outputs log records as JSON for Loki ingestion."""

    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "service": getattr(record, "service", "unknown"),
            "request_id": get_request_id(),
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        if record.exc_info and record.exc_info[0] is not None:
            log_data["exception"] = self.formatException(record.exc_info)

        # Include any extra= fields passed by the caller
        base_keys = set(logging.LogRecord("", 0, "", 0, "", (), None).__dict__.keys())
        extra_keys = set(record.__dict__.keys()) - base_keys
        for key in extra_keys:
            if key not in ("service",):
                log_data[key] = getattr(record, key)

        return json.dumps(log_data)


def setup_logging(service_name: str, level: str = "INFO") -> None:
    """Configure structured JSON logging for a service."""
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    root_logger.handlers.clear()

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())
    root_logger.addHandler(handler)

    # Suppress noisy third-party libs
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)


def get_logger(service_name: str) -> logging.LoggerAdapter:
    """Get a logger with service context baked in."""
    logger = logging.getLogger(service_name)
    return logging.LoggerAdapter(logger, {"service": service_name})
