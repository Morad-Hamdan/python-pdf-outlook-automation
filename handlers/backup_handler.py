from pathlib import Path
import shutil
from datetime import datetime, timedelta
from typing import List, Optional


class BackupHandler:
    """Automatic local backup with structure preservation and cleanup."""

    def __init__(self, config: dict, logger, base_dir: Optional[Path] = None):
        self.config = config
        self.logger = logger
        self.base_dir = base_dir or Path.cwd()
        self.backup_config = config.get("backup", {})
        self._ensure_backup_dir()

    def _ensure_backup_dir(self):
        backup_path = self._get_backup_path()
        backup_path.mkdir(parents=True, exist_ok=True)
        self.logger.info(f"Backup directory ready: {backup_path}")

    def _get_backup_path(self) -> Path:
        relative = self.backup_config.get("backup_dir", "backup/local_backup")
        return (self.base_dir / relative).resolve()

    def _get_storage_base(self) -> Path:
        return (self.base_dir / "storage").resolve()

    def run_backup(self) -> bool:
        if not self.backup_config.get("enabled", True):
            self.logger.info("Backup disabled in configuration.")
            return False

        try:
            storage_base = self._get_storage_base()
            backup_base = self._get_backup_path()
            timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
            backup_dest = backup_base / f"backup_{timestamp}"

            preserve = self.backup_config.get("preserve_structure", True)
            if preserve:
                shutil.copytree(str(storage_base), str(backup_dest), dirs_exist_ok=False)
            else:
                backup_dest.mkdir(parents=True, exist_ok=True)
                for item in storage_base.rglob("*"):
                    if item.is_file():
                        rel_path = item.relative_to(storage_base)
                        dest_file = backup_dest / rel_path
                        dest_file.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(str(item), str(dest_file))

            self.logger.info(
                f"Backup completed: {backup_dest.name} "
                f"({self._dir_size(backup_dest) / 1024 / 1024:.1f} MB)"
            )
            self._cleanup_old_backups()
            return True

        except Exception as e:
            self.logger.error(f"Backup failed: {e}")
            return False

    def _cleanup_old_backups(self):
        max_days = self.backup_config.get("max_backup_age_days", 90)
        if max_days <= 0:
            return

        backup_base = self._get_backup_path()
        cutoff = datetime.now() - timedelta(days=max_days)
        removed = 0

        for item in backup_base.iterdir():
            if item.is_dir() and item.name.startswith("backup_"):
                try:
                    date_part = item.name.replace("backup_", "")
                    item_time = datetime.strptime(date_part, "%Y-%m-%d_%H%M%S")
                    if item_time < cutoff:
                        shutil.rmtree(str(item))
                        self.logger.info(f"Old backup removed: {item.name}")
                        removed += 1
                except (ValueError, OSError):
                    continue

        if removed:
            self.logger.info(f"Cleanup: {removed} backup(s) deleted")

    def _dir_size(self, path: Path) -> int:
        return sum(f.stat().st_size for f in path.rglob("*") if f.is_file())

    def list_backups(self) -> List[Path]:
        backup_base = self._get_backup_path()
        return sorted(
            [d for d in backup_base.iterdir() if d.is_dir() and d.name.startswith("backup_")],
            reverse=True
        )
