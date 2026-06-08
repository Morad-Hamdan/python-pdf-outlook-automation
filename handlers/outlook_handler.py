import pythoncom
import win32com.client
from datetime import datetime
from typing import List, Optional


class OutlookHandler:
    """Connexion à Outlook Desktop, lecture boîte partagée, extraction des pièces jointes."""

    def __init__(self, config: dict, logger):
        self.config = config
        self.logger = logger
        self.outlook_config = config.get("outlook", {})
        self.filters_config = config.get("filters", {})
        self.target_sender = config.get("target_sender", {})
        self._namespace = None
        self._inbox = None

    def connect(self) -> bool:
        try:
            pythoncom.CoInitialize()
            outlook = win32com.client.Dispatch("Outlook.Application").GetNamespace("MAPI")
            self._namespace = outlook
            self.logger.info("Connecté à Outlook Desktop.")
            return True
        except Exception as e:
            self.logger.error(f"Impossible de se connecter à Outlook : {e}")
            return False

    def get_inbox(self) -> bool:
        """Targets shared mailbox > subfolder.
        Falls back to default Inbox if not found."""
        try:
            mailbox_name = self.config.get("shared_mailbox", {}).get("name", "")
            if mailbox_name:
                inbox_name = self.outlook_config.get("inbox_folder", "Boîte de réception")
                subfolder = self.config.get("shared_mailbox", {}).get("subfolder", "")
                try:
                    if subfolder:
                        self._inbox = (
                            self._namespace.Folders(mailbox_name)
                            .Folders[inbox_name]
                            .Folders[subfolder]
                        )
                        self.logger.info(
                            f"Boîte ciblée : {mailbox_name} > {inbox_name} > {subfolder}"
                        )
                    else:
                        self._inbox = self._namespace.Folders(mailbox_name).Folders[inbox_name]
                        self.logger.info(f"Boîte ciblée : {mailbox_name} > {inbox_name}")
                except Exception:
                    self.logger.warning(
                        f"Boîte '{mailbox_name}' introuvable. Utilisation de l'Inbox par défaut."
                    )
                    self._inbox = self._namespace.GetDefaultFolder(6)
            else:
                self._inbox = self._namespace.GetDefaultFolder(6)
                self.logger.info("Inbox par défaut utilisée")
            return True
        except Exception as e:
            self.logger.error(f"Impossible d'accéder à la boîte : {e}")
            return False

    def get_unread_emails(self) -> List:
        emails = []
        try:
            items = self._inbox.Items
            items.Sort("[ReceivedTime]", True)
            count = items.Count
            self.logger.info(f"Total emails dans Inbox : {count}")

            for mail in items:
                try:
                    if mail.Class != 43:
                        continue
                    if mail.UnRead:
                        emails.append(mail)
                except Exception:
                    continue

            self.logger.info(f"Emails non lus détectés : {len(emails)}")
            return emails

        except Exception as e:
            self.logger.error(f"Erreur lors de la lecture des emails : {e}")
            return []

    def email_has_attachments(self, mail) -> bool:
        try:
            return mail.Attachments.Count > 0
        except Exception:
            return False

    def get_attachments(self, mail) -> List:
        attachments = []
        try:
            for i in range(1, mail.Attachments.Count + 1):
                attachments.append(mail.Attachments.Item(i))
        except Exception as e:
            self.logger.error(
                f"Erreur extraction PJ pour '{self._safe_subject(mail)}': {e}"
            )
        return attachments

    def is_target_sender(self, mail) -> bool:
        target_email = self.target_sender.get("email", "").lower()
        if not target_email:
            return True
        sender = self._get_sender_email(mail).lower()
        return target_email in sender

    def get_recipients(self, mail) -> str:
        try:
            return mail.To or ""
        except Exception:
            return ""

    def mark_as_read(self, mail) -> bool:
        try:
            if self.outlook_config.get("mark_as_read", True):
                mail.UnRead = False
                mail.Save()
                self.logger.debug(f"Marqué lu : {self._safe_subject(mail)}")
                return True
        except Exception as e:
            self.logger.warning(f"Impossible de marquer lu : {e}")
        return False

    def move_to_processed(self, mail) -> bool:
        try:
            if not self.outlook_config.get("move_to_processed", True):
                return False

            folder_name = "Processed"
            mailbox_name = self.config.get("shared_mailbox", {}).get("name", "")
            try:
                if mailbox_name:
                    dest_folder = self._namespace.Folders(mailbox_name).Folders(folder_name)
                else:
                    dest_folder = self._namespace.Folders.Item(1).Folders(folder_name)
            except Exception:
                if mailbox_name:
                    try:
                        dest_folder = self._namespace.Folders(mailbox_name).Folders.Add(folder_name)
                    except Exception:
                        self.logger.warning("Impossible de créer Processed dans la boîte partagée")
                        return False
                else:
                    dest_folder = self._namespace.Folders.Item(1).Folders.Add(folder_name)

            mail.Move(dest_folder)
            self.logger.info(f"Déplacé vers {folder_name} : {self._safe_subject(mail)}")
            return True
        except Exception as e:
            self.logger.warning(f"Impossible de déplacer l'email : {e}")
            return False

    def _safe_subject(self, mail) -> str:
        return (mail.Subject or "(sans objet)")[:80]

    def _get_sender_email(self, mail) -> str:
        try:
            return mail.SenderEmailAddress or ""
        except Exception:
            try:
                return mail.Sender.Name or ""
            except Exception:
                return "unknown@unknown.com"

    def get_sender_name(self, mail) -> str:
        try:
            return mail.SenderName or "unknown"
        except Exception:
            return "unknown"

    def get_received_time(self, mail) -> Optional[datetime]:
        try:
            return mail.ReceivedTime
        except Exception:
            return None

    def get_subject(self, mail) -> str:
        return mail.Subject or "(no subject)"
