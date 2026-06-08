# Email_Automation v1.0.0

> Surveille la boîte partagée "Fournisseurs Factures", filtre les emails de **axapta@mecahers.fr**, télécharge les pièces jointes (PDF/XLSX/XLS) et les achemine dans des dossiers selon les destinataires.

---

## Fonctionnalités

| Fonctionnalité | Description |
|---------|-------------|
| Boîte partagée | Cible une boîte aux lettres partagée Outlook + sous-dossier (ex: "MECAHERS") |
| Filtre expéditeur | Ne traite que les emails de **axapta@mecahers.fr** |
| Routage intelligent | Aiguillage vers `Seulement_Fournisseurs_Factures` ou `Avec_Adnen_KLAI` selon le champ `To` |
| Auto-téléchargement | Détecte et sauvegarde les pièces jointes des nouveaux emails non lus |
| Renommage automatique | `{date}_{subject}_{filename}.pdf` |
| Limitation formats | Seuls .pdf, .xlsx, .xls sont conservés |
| Anti-doublons | Détection par nom + taille (hash SHA-256 optionnel) |
| Journalisation | Logs tournants + historique CSV des fichiers traités |
| Backup automatique | Sauvegarde locale avec nettoyage automatique |
| Portable | Aucun chemin codé en dur, aucun service cloud |

---

## Installation

### Depuis le ZIP

1. **Extraire** `Email_Automation_v1.0.0.zip` dans n'importe quel dossier
2. **Double-cliquer** sur `install.bat`
3. **Éditer** `config.json` si nécessaire (bloc-notes)
4. **Tester** : `python main.py --once`

---

## Configuration

Ouvrez `config.json` dans un éditeur de texte.

### Paramètres essentiels

```json
"shared_mailbox": {
    "name": "Fournisseurs Factures",
    "subfolder": "MECAHERS"
},
"target_sender": {
    "email": "axapta@mecahers.fr"
},
"attachments": {
    "allowed_extensions": [".pdf", ".xlsx", ".xls"]
}
```

### Dossiers de destination

```json
"target_folders": {
    "seulement_fournisseurs": "Documents/Seulement_Fournisseurs_Factures",
    "avec_adnen_klai": "Documents/Avec_Adnen_KLAI",
    "fallback": "storage/Others"
}
```

### Routage

- **"Fournisseurs Factures" seul** dans `To` → `Seulement_Fournisseurs_Factures`
- **"Fournisseurs Factures" + "Adnen KLAI"** dans `To` → `Avec_Adnen_KLAI`

---

## Utilisation

### Mode test (une seule exécution)

```powershell
python main.py --once
```

### Mode monitoring continu

```powershell
python main.py
```

`Ctrl+C` pour arrêter.

---

## Tâche planifiée (exécution automatique)

Faire un clic droit sur `setup_task.ps1` → **Exécuter avec PowerShell** (en tant qu'Administrateur).

### Commandes de gestion

```powershell
# Arrêter
Stop-ScheduledTask -TaskName "Email_Automation"
# Désactiver
Disable-ScheduledTask -TaskName "Email_Automation"
# Réactiver
Enable-ScheduledTask -TaskName "Email_Automation"
# Supprimer
Unregister-ScheduledTask -TaskName "Email_Automation" -Confirm:$false
```

---

## Dépannage

| Problème | Solution |
|---------|----------|
| `Python is not recognized` | Installer Python — cocher "Add to PATH" |
| `Outlook is not detected` | Outlook Desktop doit être installé et ouvert |
| `Aucune pièce jointe traitée` | Vérifier `target_sender` dans config.json |
| `Permission denied` | Exécuter PowerShell en Administrateur |

### Logs

```powershell
notepad logs\app.log
notepad logs\errors.log
```

---

## Structure du projet

```
Email_Automation/
├── main.py                     # Point d'entrée
├── version.py                  # Version
├── config.json                 # Configuration (spécifique à l'utilisateur)
├── sample_config.json          # Template de configuration
├── requirements.txt            # Dépendances
├── install.bat                 # Script d'installation
├── setup_task.ps1              # Script tâche planifiée
├── .gitignore
├── LICENSE                     # MIT
├── CHANGELOG.md
├── RELEASE_NOTES.md
├── README.md
├── handlers/
│   ├── outlook_handler.py      # Connexion Outlook
│   ├── file_handler.py         # Sauvegarde et routage des fichiers
│   ├── duplicate_checker.py    # Détection des doublons
│   ├── backup_handler.py       # Sauvegarde locale
│   ├── config_handler.py       # Gestion de la configuration
│   └── logger.py               # Système de journalisation
├── logs/                       # Journaux applicatifs
├── storage/                    # Pièces jointes classées
├── Documents/                  # Dossiers de routage
│   ├── Seulement_Fournisseurs_Factures/
│   └── Avec_Adnen_KLAI/
└── backup/                     # Sauvegardes locales
```

---

## Sécurité

- **Zéro cloud** — tout le traitement est local
- **Zéro transfert** — aucun email ne quitte votre machine
- **Zéro identifiant** — utilise votre session Outlook existante

---

## Licence

MIT — voir [LICENSE](LICENSE).
