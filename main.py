"""
Email_Automation
Monitors a shared mailbox, filters by sender,
routes attachments according to recipients (To field).

Usage:
    python main.py              # Continuous monitoring
    python main.py --once       # Single execution
"""

import sys
import time
from pathlib import Path

from version import VERSION
from handlers.config_handler import ConfigHandler
from handlers.logger import AppLogger
from handlers.outlook_handler import OutlookHandler
from handlers.file_handler import FileHandler
from handlers.duplicate_checker import DuplicateChecker
from handlers.backup_handler import BackupHandler

BASE_DIR = Path(__file__).resolve().parent


def verify_directories():
    """Crée les dossiers nécessaires s'ils n'existent pas."""
    paths = [
        "logs",
        "storage",
        "storage/PDF",
        "storage/Excel",
        "storage/CSV",
        "storage/Others",
        "storage/Errors",
        "storage/Archive",
        "backup",
        "backup/local_backup",
        "Documents",
        "Documents/Seulement_Fournisseurs_Factures",
        "Documents/Avec_Adnen_KLAI",
    ]
    for rel_path in paths:
        p = (BASE_DIR / rel_path).resolve()
        p.mkdir(parents=True, exist_ok=True)


def is_attachment_allowed(attachment, config: dict) -> bool:
    """Vérifie si l'extension du fichier est autorisée."""
    allowed = config.get("attachments", {}).get("allowed_extensions", [])
    ext = Path(attachment.FileName).suffix.lower()
    return ext in allowed


def process_email(mail, file_handler, duplicate_checker, outlook, logger, config):
    """Traite un email : vérifie expéditeur, aiguillage par destinataire,
    sauvegarde PJ, marque lu, archive."""
    processed_count = 0
    subject = outlook.get_subject(mail)
    sender = outlook.get_sender_name(mail)
    sender_email = outlook._get_sender_email(mail)
    received_time = outlook.get_received_time(mail)
    recipients = outlook.get_recipients(mail)

    logger.info(f"Traitement: '{subject}' de {sender} ({sender_email})")
    logger.info(f"  Destinataires: {recipients}")

    # Filtre 1 : expéditeur cible (axapta@mecahers.fr)
    if not outlook.is_target_sender(mail):
        logger.info(f"Expéditeur non cible, ignoré: {sender_email}")
        outlook.mark_as_read(mail)
        return 0

    # Filtre 2 : pièces jointes présentes
    if not outlook.email_has_attachments(mail):
        logger.debug(f"Aucune PJ: {subject}")
        outlook.mark_as_read(mail)
        return 0

    attachments = outlook.get_attachments(mail)
    logger.info(f"  -> {len(attachments)} pièce(s) jointe(s)")

    for att in attachments:
        try:
            original_name = att.FileName
            ext = Path(original_name).suffix.lower()

            if not is_attachment_allowed(att, config):
                logger.info(f"Extension non autorisée: {original_name}")
                logger.log_processed(
                    subject, sender, original_name, ext, 0,
                    "N/A", "SKIPPED", "Extension non autorisée"
                )
                continue

            success, saved_path, msg = file_handler.save_attachment(
                att, sender, subject, received_time, recipients
            )
            if not success:
                logger.log_processed(
                    subject, sender, original_name, ext, 0,
                    "Errors", "FAILED", msg
                )
                continue

            file_size = saved_path.stat().st_size
            is_dup, dup_path = duplicate_checker.is_duplicate(saved_path, file_size)
            if is_dup:
                new_path = duplicate_checker.resolve_duplicate_name(saved_path)
                saved_path.rename(new_path)
                logger.info(f"Doublon évité, renommé: {new_path.name}")
                saved_path = new_path

            target_folder = saved_path.parent.name
            size_kb = saved_path.stat().st_size / 1024
            logger.log_processed(
                subject, sender, saved_path.name, ext,
                size_kb, target_folder, "OK", ""
            )
            processed_count += 1

        except Exception as e:
            logger.error(f"Erreur traitement PJ {att.FileName}: {e}")
            logger.log_processed(
                subject, sender, att.FileName,
                Path(att.FileName).suffix.lower(), 0,
                "Errors", "ERROR", str(e)
            )

    outlook.mark_as_read(mail)
    outlook.move_to_processed(mail)

    return processed_count


def run_once(config_handler, logger):
    """Exécute un cycle complet de traitement."""
    config = config_handler.get_all()
    base_dir = config_handler.get_base_dir()
    total_processed = 0

    verify_directories()

    file_handler = FileHandler(config, logger, base_dir=base_dir)
    duplicate_checker = DuplicateChecker(config)
    backup_handler = BackupHandler(config, logger, base_dir=base_dir)

    outlook = OutlookHandler(config, logger)
    if not outlook.connect():
        logger.error("Connexion Outlook impossible. Arrêt.")
        return 0

    if not outlook.get_inbox():
        logger.error("Accès à la boîte impossible. Arrêt.")
        return 0

    unread_emails = outlook.get_unread_emails()
    if not unread_emails:
        logger.info("Aucun email non lu.")
    else:
        logger.info(f"Traitement de {len(unread_emails)} email(s)...")
        for mail in unread_emails:
            try:
                processed = process_email(
                    mail, file_handler, duplicate_checker,
                    outlook, logger, config
                )
                total_processed += processed
            except Exception as e:
                logger.error(f"Erreur fatale sur un email: {e}")

    backup_handler.run_backup()

    logger.info(f"Cycle terminé. {total_processed} fichier(s) traité(s).")
    return total_processed


def main():
    """Point d'entrée."""
    config_path = BASE_DIR / "config.json"

    try:
        config_handler = ConfigHandler(str(config_path), base_dir=BASE_DIR)
    except (FileNotFoundError, KeyError, ValueError) as e:
        print(f"ERREUR CONFIG: {e}", file=sys.stderr)
        print("Copiez sample_config.json vers config.json et modifiez-le.", file=sys.stderr)
        sys.exit(1)

    config = config_handler.get_all()
    logger = AppLogger(config, base_dir=BASE_DIR)

    logger.info("=" * 60)
    logger.info(f"Email_Automation v{VERSION} démarré")
    logger.info(f"Boîte cible: {config.get('shared_mailbox', {}).get('name', 'Défaut')}")
    logger.info(f"Expéditeur: {config.get('target_sender', {}).get('email', 'Tous')}")
    logger.info("=" * 60)

    scheduler_config = config.get("scheduler", {})
    interval_minutes = scheduler_config.get("interval_minutes", 5)

    if "--once" in sys.argv or interval_minutes <= 0:
        run_once(config_handler, logger)
    else:
        logger.info(f"Mode monitoring: toutes les {interval_minutes} min")
        logger.info("Ctrl+C pour arrêter.")
        while True:
            try:
                run_once(config_handler, logger)
            except KeyboardInterrupt:
                logger.info("Arrêt demandé par l'utilisateur.")
                break
            except Exception as e:
                logger.error(f"Erreur cycle principal: {e}")
            time.sleep(interval_minutes * 60)

    logger.info("Email_Automation arrêté.")


if __name__ == "__main__":
    main()
