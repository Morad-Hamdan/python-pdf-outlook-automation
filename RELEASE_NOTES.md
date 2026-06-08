# Email_Automation v1.0.0 — Release Notes

**Release date** : 2026-05-10  
**License** : MIT  
**Distribution** : ZIP / GitHub

---

## Overview

Email_Automation v1.0.0 is the initial stable release. It monitors the "Fournisseurs Factures" shared mailbox (subfolder "MECAHERS"), filters emails from **axapta@mecahers.fr**, downloads PDF/XLSX/XLS attachments, and routes them into `Seulement_Fournisseurs_Factures` or `Avec_Adnen_KLAI` based on the `To` field. Everything runs locally — no cloud, no AI, no technical skills required.

---

## What's Included

| Component | Description |
|-----------|-------------|
| `main.py` | Application entry point (one-shot or monitoring) |
| `handlers/` | 6 Python modules (outlook, file, duplicate, backup, config, logger) |
| `install.bat` | One-click installation script |
| `setup_task.ps1` | Windows Task Scheduler setup |
| `sample_config.json` | Configuration template |
| `version.py` | Version identifier |
| `README.md` | User documentation |
| `CHANGELOG.md` | Version history |
| `LICENSE` | MIT License |

---

## Requirements

- Windows 10 or 11 (64-bit)
- Microsoft Outlook Desktop (2016, 2019, 2021, or Microsoft 365)
- Python 3.8 or newer

---

## Release Checklist

### For the distributor

- [ ] Source code audited — no personal data, no hardcoded paths
- [ ] All `__pycache__` directories removed
- [ ] `logs/` directory clean (only `.gitkeep`)
- [ ] `storage/` subdirectories clean (only `.gitkeep`)
- [ ] `backup/` directory clean (only `.gitkeep`)
- [ ] `config.json` removed or cleaned (use `sample_config.json` instead)
- [ ] `sample_config.json` contains no personal/default values
- [ ] `install.bat` tested on clean machine
- [ ] `setup_task.ps1` tested
- [ ] Syntax check passed on all `.py` files
- [ ] README reviewed for clarity
- [ ] Git repository initialized with `.gitignore`
- [ ] Tag `v1.0.0` created

### ZIP package checklist

- [ ] ZIP named `Email_Automation_v1.0.0.zip`
- [ ] ZIP contains root folder `Email_Automation_v1.0.0/`
- [ ] No `__pycache__` in ZIP
- [ ] No `logs/` content in ZIP
- [ ] No `storage/` content in ZIP
- [ ] No `backup/` content in ZIP
- [ ] No `config.json` in ZIP (only `sample_config.json`)

### GitHub release

- [ ] Release title: `v1.0.0 — Initial Release`
- [ ] Tag: `v1.0.0`
- [ ] Release notes link to `RELEASE_NOTES.md`
- [ ] ZIP artifact attached
- [ ] Screenshot or demo GIF (optional)

---

## User Installation Checklist

- [ ] Python 3.8+ installed (check: `python --version`)
- [ ] Outlook Desktop installed and configured
- [ ] Project folder extracted
- [ ] `install.bat` executed (double-click)
- [ ] `config.json` edited (notepad or editor)
- [ ] One-shot test run: `python main.py --once`
- [ ] Logs checked: `logs/app.log`
- [ ] Task scheduled: `setup_task.ps1` (as Admin)

---

## Version History

See [CHANGELOG.md](CHANGELOG.md).

---

## Support

For issues, questions, or contributions:

1. Check [README.md](README.md) FAQ and Troubleshooting
2. Open an issue on GitHub
3. Contact the maintainer

---

## Distribution Notes

### ZIP structure

```
Email_Automation_v1.0.0.zip
└── Email_Automation_v1.0.0/
    ├── main.py
    ├── version.py
    ├── requirements.txt
    ├── sample_config.json
    ├── install.bat
    ├── setup_task.ps1
    ├── README.md
    ├── LICENSE
    ├── CHANGELOG.md
    ├── RELEASE_NOTES.md
    ├── .gitignore
    ├── handlers/
    │   └── ...
    ├── logs/           (contains .gitkeep)
    ├── storage/        (contains .gitkeep in each subdir)
    └── backup/         (contains .gitkeep)
```

### GitHub repo

```
Repository: Email_Automation
Description: Automatically download and organize Outlook attachments — no cloud, no AI
Topics: outlook, automation, attachments, pywin32, windows, python
```
