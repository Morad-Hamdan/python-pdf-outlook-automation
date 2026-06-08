import json
from pathlib import Path
from typing import Any, Dict, Optional


class ConfigHandler:
    """Charge, valide et fournit l'accès à la configuration."""

    REQUIRED_KEYS = [
        "outlook", "attachments", "storage",
        "backup", "logging", "scheduler", "duplicate_check"
    ]

    def __init__(self, config_path: str = "config.json", base_dir: Optional[Path] = None):
        self.base_dir = base_dir or Path.cwd()
        self.config_path = self.base_dir / config_path
        self._config: Dict[str, Any] = {}
        self._load()
        self._validate()

    def _load(self):
        if not self.config_path.exists():
            raise FileNotFoundError(
                f"Configuration file not found: {self.config_path}"
            )
        with open(self.config_path, "r", encoding="utf-8") as f:
            self._config = json.load(f)

    def _validate(self):
        missing = [k for k in self.REQUIRED_KEYS if k not in self._config]
        if missing:
            raise KeyError(
                f"Missing required keys in config: {', '.join(missing)}"
            )
        ext = self._config.get("attachments", {}).get("allowed_extensions", [])
        if not ext:
            raise ValueError(
                "allowed_extensions is empty or missing in config."
            )

    def get(self, key: str, default: Any = None) -> Any:
        keys = key.split(".")
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
            if value is None:
                return default
        return value

    def get_all(self) -> Dict[str, Any]:
        return self._config

    def get_base_dir(self) -> Path:
        return self.base_dir

    def resolve_path(self, relative_path: str) -> Path:
        return (self.base_dir / relative_path).resolve()
