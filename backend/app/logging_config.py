import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class JsonFormatter(logging.Formatter):
    """
    Format log records as JSON.
    """

    def format(self, record: logging.LogRecord) -> str:
        log_data: dict[str, Any] = {
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        structured_fields = (
            "event",
            "architecture_file",
            "rule_id",
            "status",
            "violation_count",
            "component_count",
            "relationship_count",
            "duration_ms",
        )

        for field in structured_fields:
            value = getattr(
                record,
                field,
                None,
            )

            if value is not None:
                log_data[field] = value

        if record.exc_info:
            log_data["exception"] = (
                self.formatException(
                    record.exc_info
                )
            )

        return json.dumps(
            log_data,
            ensure_ascii=False,
        )


class ExceptionOnlyFilter(logging.Filter):
    """
    Allow only log records that contain exception information.
    """

    def filter(
        self,
        record: logging.LogRecord,
    ) -> bool:
        return record.exc_info is not None


def configure_logging() -> Path:
    """
    Configure application logging.

    All logs are written to a timestamped file under .logs/.

    Only records containing exception information are also
    written to the console.

    Returns the created log file path.
    """

    project_root = Path(
        __file__
    ).resolve().parents[2]

    log_directory = (
        project_root / ".logs"
    )

    log_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    log_filename = datetime.now().strftime(
        "%Y-%m-%d.log"
    )

    log_file = (
        log_directory
        / log_filename
    )

    formatter = JsonFormatter()

    # ---------------------------------------------------------
    # File handler
    # ---------------------------------------------------------

    file_handler = logging.FileHandler(
        log_file,
        encoding="utf-8",
    )

    file_handler.setLevel(
        logging.DEBUG
    )

    file_handler.setFormatter(
        formatter
    )

    # ---------------------------------------------------------
    # Console handler
    # Exceptions only
    # ---------------------------------------------------------

    console_handler = logging.StreamHandler(
        sys.stderr
    )

    console_handler.setLevel(
        logging.ERROR
    )

    console_handler.addFilter(
        ExceptionOnlyFilter()
    )

    console_handler.setFormatter(
        formatter
    )

    # ---------------------------------------------------------
    # Root logger
    # ---------------------------------------------------------

    root_logger = logging.getLogger()

    root_logger.handlers.clear()

    root_logger.setLevel(
        logging.DEBUG
    )

    root_logger.addHandler(
        file_handler
    )

    root_logger.addHandler(
        console_handler
    )

    return log_file