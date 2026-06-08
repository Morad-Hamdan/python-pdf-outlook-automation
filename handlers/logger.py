import logging
import csv
from pathlib import Path
from datetime import datetime
from logging.handlers import RotatingFileHandler
from typing import Optional


class AppLogger:
    """Professional logger with rotation, dedicated error file, and CSV tracking."""

    def __init__(self, config: dict, base_dir: Optional[Path] = None):
        self.config = config
        self.base_dir = base_dir or Path.cwd()
        self.log_config = config["logging"]
        self._setup_app_logger()
        self._setup_error_logger()

    def _resolve_path(self, relative_path: str) -> Path:
        return (self.base_dir / relative_path).resolve()

    def _setup_app_logger(self):
        path = self._resolve_path(self.log_config["app_log"])
        path.parent.mkdir(parents=True, exist_ok=True)

        max_bytes = self.log_config.get("max_log_size_mb", 10) * 1024 * 1024
        backup_count = self.log_config.get("backup_count", 5)

        handler = RotatingFileHandler(
            path, maxBytes=max_bytes, backupCount=backup_count, encoding="utf-8"
        )
        handler.setLevel(logging.INFO)
        handler.setFormatter(logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        ))

        console = logging.StreamHandler()
        console.setLevel(logging.DEBUG)
        console.setFormatter(logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(message)s",
            datefmt="%H:%M:%S"
        ))

        self.app_logger = logging.getLogger("EmailAutomation")
        self.app_logger.setLevel(logging.DEBUG)
        self.app_logger.addHandler(handler)
        self.app_logger.addHandler(console)

    def _setup_error_logger(self):
        path = self._resolve_path(self.log_config["error_log"])
        path.parent.mkdir(parents=True, exist_ok=True)

        handler = RotatingFileHandler(
            path, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
        )
        handler.setLevel(logging.ERROR)
        handler.setFormatter(logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        ))

        self.error_logger = logging.getLogger("EmailAutomation.Error")
        self.error_logger.setLevel(logging.ERROR)
        self.error_logger.addHandler(handler)

    def info(self, message: str):
        self.app_logger.info(message)

    def warning(self, message: str):
        self.app_logger.warning(message)

    def error(self, message: str, exc_info: bool = True):
        self.app_logger.error(message, exc_info=exc_info)
        self.error_logger.error(message, exc_info=exc_info)

    def debug(self, message: str):
        self.app_logger.debug(message)

    def log_processed(
        self,
        email_subject: str,
        sender: str,
        filename: str,
        file_type: str,
        file_size_kb: float,
        target_folder: str,
        status: str,
        notes: str = ""
    ):
        csv_path = self._resolve_path(self.log_config["processed_csv"])
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        is_new = not csv_path.exists()

        headers = [
            "timestamp", "email_subject", "sender", "filename",
            "file_type", "file_size_kb", "target_folder", "status", "notes"
        ]

        with open(csv_path, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if is_new:
                writer.writerow(headers)
            writer.writerow([
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                email_subject,
                sender,
                filename,
                file_type,
                round(file_size_kb, 2),
                target_folder,
                status,
                notes
            ])

        self.info(f"CSV logged: {filename} -> {status}")
