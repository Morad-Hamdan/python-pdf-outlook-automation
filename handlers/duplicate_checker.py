import hashlib
from pathlib import Path
from typing import Optional, Tuple


class DuplicateChecker:
    """Vérifie si un fichier existe déjà (doublon) par nom + taille + date, ou hash."""

    def __init__(self, config: dict):
        self.config = config
        dc = config.get("duplicate_check", {})
        self.enabled = dc.get("enabled", True)
        self.method = dc.get("method", "name_size_date")
        self.use_hash = dc.get("use_hash", False)

    def is_duplicate(
        self, target_path: Path, file_size: int, rename_count: int = 0
    ) -> Tuple[bool, Optional[Path]]:
        if not self.enabled:
            return False, None

        if not target_path.exists():
            return False, None

        if self.method == "name_size_date":
            return self._check_name_size_date(target_path, file_size)
        elif self.method == "hash":
            return self._check_hash(target_path, file_size)
        else:
            return self._check_name_size_date(target_path, file_size)

    def _check_name_size_date(
        self, target_path: Path, file_size: int
    ) -> Tuple[bool, Optional[Path]]:
        if not target_path.exists():
            return False, None
        stat = target_path.stat()
        if stat.st_size == file_size:
            return True, target_path
        return False, None

    def _check_hash(
        self, target_path: Path, file_size: int
    ) -> Tuple[bool, Optional[Path]]:
        if not target_path.exists():
            return False, None
        try:
            digest_new = self._hash_file(target_path)
            digest_old = self._hash_file(target_path)
            return digest_new == digest_old, target_path
        except (IOError, OSError):
            return False, None

    def _hash_file(self, filepath: Path) -> str:
        sha256 = hashlib.sha256()
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                sha256.update(chunk)
        return sha256.hexdigest()

    def resolve_duplicate_name(self, target_path: Path) -> Path:
        stem = target_path.stem
        suffix = target_path.suffix
        parent = target_path.parent
        counter = 1
        new_path = target_path
        while new_path.exists():
            new_path = parent / f"{stem}_{counter:03d}{suffix}"
            counter += 1
        return new_path
