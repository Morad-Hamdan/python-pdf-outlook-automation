from pathlib import Path
import shutil
from typing import Optional, Tuple
from datetime import datetime
import re


class FileHandler:
    """Sauvegarde, renomme et achemine les fichiers par destinataire."""

    def __init__(self, config: dict, logger, base_dir: Optional[Path] = None):
        self.config = config
        self.logger = logger
        self.base_dir = base_dir or Path.cwd()
        self.storage_config = config.get("storage", {})
        self.attachments_config = config.get("attachments", {})
        self.target_folders_config = config.get("target_folders", {})
        self._ensure_folders()

    def _ensure_folders(self):
        folders = self.storage_config.get("folders", {})
        for name, path in folders.items():
            folder = (self.base_dir / path).resolve()
            folder.mkdir(parents=True, exist_ok=True)
        target_dirs = self.target_folders_config.values()
        for rel_path in target_dirs:
            folder = (self.base_dir / rel_path).resolve()
            folder.mkdir(parents=True, exist_ok=True)

    def get_routing_target(self, recipients: str) -> Path:
        """Choisit le dossier de destination selon les destinataires (To)."""
        folders_config = self.target_folders_config
        recipients_lower = recipients.lower()

        has_adnen = "adnen klai" in recipients_lower
        has_fournisseurs = "fournisseurs factures" in recipients_lower

        if has_fournisseurs and has_adnen:
            relative = folders_config.get("avec_adnen_klai", "Documents/Avec_Adnen_KLAI")
            self.logger.info(f"Aiguillage: Adnen KLAI présent -> Avec_Adnen_KLAI")
        elif has_fournisseurs:
            relative = folders_config.get("seulement_fournisseurs", "Documents/Seulement_Fournisseurs_Factures")
            self.logger.info(f"Aiguillage: Fournisseurs seul -> Seulement_Fournisseurs_Factures")
        else:
            relative = folders_config.get("fallback", "storage/Others")
            self.logger.info(f"Aiguillage: destinataires inconnus -> Others")

        return (self.base_dir / relative).resolve()

    def build_filename(
        self,
        sender: str,
        subject: str,
        original_name: str,
        received_time: Optional[datetime] = None
    ) -> str:
        pattern = self.attachments_config.get(
            "rename_pattern", "{date}_{sender}_{subject}_{filename}"
        )
        date_str = (received_time or datetime.now()).strftime("%Y-%m-%d")
        safe_sender = self._sanitize(sender)
        safe_subject = self._sanitize(subject)[:60]
        safe_filename = self._sanitize(Path(original_name).stem)

        result = pattern
        result = result.replace("{date}", date_str)
        result = result.replace("{sender}", safe_sender)
        result = result.replace("{subject}", safe_subject)
        result = result.replace("{filename}", safe_filename)
        result = self._sanitize(result)
        return result

    def _sanitize(self, name: str) -> str:
        name = re.sub(r'[<>:"/\\|?*]', "_", name)
        name = re.sub(r'\s+', "_", name).strip("_. ")
        return name if name else "unnamed"

    def save_attachment(
        self,
        attachment,
        sender: str,
        subject: str,
        received_time: Optional[datetime] = None,
        recipients: str = ""
    ) -> Tuple[bool, Optional[Path], str]:
        try:
            original_name = attachment.FileName
            ext = Path(original_name).suffix.lower()

            max_size_mb = self.attachments_config.get("max_file_size_mb", 25)
            if attachment.size > max_size_mb * 1024 * 1024:
                msg = (
                    f"Fichier trop volumineux: {original_name} "
                    f"({attachment.size / 1024 / 1024:.1f} MB)"
                )
                self.logger.warning(msg)
                return False, None, msg

            target_folder = self.get_routing_target(recipients)
            clean_name = self.build_filename(sender, subject, original_name, received_time)
            final_name = f"{clean_name}{ext}"
            target_path = target_folder / final_name

            errors_dir = (self.base_dir / self.storage_config.get("folders", {}).get(
                "Errors", "storage/Errors"
            )).resolve()
            errors_dir.mkdir(parents=True, exist_ok=True)
            temp_path = errors_dir / original_name

            attachment.SaveAsFile(str(temp_path))
            shutil.move(str(temp_path), str(target_path))

            size_kb = target_path.stat().st_size / 1024
            self.logger.info(
                f"Sauvegardé: {final_name} ({size_kb:.1f} KB) -> {target_folder.name}"
            )
            return True, target_path, "OK"

        except Exception as e:
            self.logger.error(f"Échec sauvegarde PJ {attachment.FileName}: {e}")
            return False, None, str(e)

    def move_to_errors(self, filepath: Path) -> Optional[Path]:
        try:
            errors_dir = (self.base_dir / self.storage_config.get("folders", {}).get(
                "Errors", "storage/Errors"
            )).resolve()
            errors_dir.mkdir(parents=True, exist_ok=True)
            target = errors_dir / filepath.name
            shutil.move(str(filepath), str(target))
            self.logger.info(f"Déplacé vers Errors: {filepath.name}")
            return target
        except Exception as e:
            self.logger.error(f"Échec déplacement vers Errors: {e}")
            return None
