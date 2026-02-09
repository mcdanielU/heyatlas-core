"""
Structured logging configuration for all services.
"""

import logging
import sys
import json
from datetime import datetime, timezone
from typing import Optional


class JSONFormatter(logging.Formatter):
    """Outputs log records as JSON for structured logging."""

    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "service": getattr(record, "service", "unknown"),
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        if record.exc_info and record.exc_info[0] is not None:
            log_data["exception"] = self.formatException(record.exc_info)

        extra_keys = set(record.__dict__.keys()) - set(logging.LogRecord("", 0, "", 0, "", (), None).__dict__.keys())
        for key in extra_keys:
            if key not in ("service",):
                log_data[key] = getattr(record, key)

        return json.dumps(log_data)


def setup_logging(service_name: str, level: str = "INFO") -> None:
    """Configure structured logging for a service."""
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    # Clear existing handlers
    root_logger.handlers.clear()

    # Console handler with JSON formatting
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())
    root_logger.addHandler(handler)

    # Reduce noise from third-party libraries
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)


def get_logger(service_name: str) -> logging.LoggerAdapter:
    """Get a logger with service context attached."""
    logger = logging.getLogger(service_name)
    return logging.LoggerAdapter(logger, {"service": service_name})
