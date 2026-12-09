import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


# Format log records as JSON.
class JsonFormatter(logging.Formatter):
    """
    Format log records as JSON.
    """

    # Build a JSON log entry from the record, including structured fields and exception
    # details when available.
    def format(self, record: logging.LogRecord) -> str:
        log_data: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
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

        # Copy available structured fields into the JSON entry.
        for field in structured_fields:
            value = getattr(
                record,
                field,
                None,
            )

            if value is not None:
                log_data[field] = value

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(
            log_data,
            ensure_ascii=False,
        )


# Allow only log records that contain exception information.
class ExceptionOnlyFilter(logging.Filter):
    """
    Allow only log records that contain exception information.
    """

    # Inspect the record's exception information to decide whether the handler should emit it.
    def filter(
        self,
        record: logging.LogRecord,
    ) -> bool:
        return record.exc_info is not None


# Attach the configured handlers to the root logger and return the log file path.
def configure_logging() -> Path:
    """
    Configure application logging.

    All logs are written to a timestamped file under .logs/.

    Only records containing exception information are also
    written to the console.

    Returns the created log file path.
    """

    project_root = Path(__file__).resolve().parents[2]

    log_directory = project_root / ".logs"

    log_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    log_filename = datetime.now().strftime("%Y-%m-%d.log")

    log_file = log_directory / log_filename

    formatter = JsonFormatter()


    file_handler = logging.FileHandler(
        log_file,
        encoding="utf-8",
    )

    file_handler.setLevel(logging.DEBUG)

    file_handler.setFormatter(formatter)


    console_handler = logging.StreamHandler(sys.stderr)

    console_handler.setLevel(logging.ERROR)

    console_handler.addFilter(ExceptionOnlyFilter())

    console_handler.setFormatter(formatter)


    root_logger = logging.getLogger()

    root_logger.handlers.clear()

    root_logger.setLevel(logging.DEBUG)

    root_logger.addHandler(file_handler)

    root_logger.addHandler(console_handler)

    return log_file
