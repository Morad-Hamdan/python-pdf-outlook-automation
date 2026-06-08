@echo off
REM ============================================================
REM  Email_Automation v1.0.0 - Installation Script
REM  Usage : Double-click or run from command prompt
REM ============================================================
title Email_Automation v1.0.0 - Installation
cd /d "%~dp0"

setlocal enabledelayedexpansion

echo ========================================
echo   Email_Automation v1.0.0
echo   Installation
echo ========================================
echo.

REM --------------------------------------------------
REM STEP 1 : Check Python
REM --------------------------------------------------
echo [1/6] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo.
    echo   Download Python from : https://www.python.org/downloads/
    echo   Make sure to check  "Add Python to PATH"  during installation.
    echo.
    pause
    exit /b 1
)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do echo   ^> Python %%i detected
echo.

REM --------------------------------------------------
REM STEP 2 : Create virtual environment (optional)
REM --------------------------------------------------
echo [2/6] Setting up Python virtual environment...
if not exist "venv" (
    python -m venv venv
    if !errorlevel! neq 0 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
    echo   ^> Virtual environment created in .\venv\
) else (
    echo   ^> Virtual environment already exists (.\venv\)
)
echo.

REM --------------------------------------------------
REM STEP 3 : Install dependencies
REM --------------------------------------------------
echo [3/6] Installing Python dependencies...
call venv\Scripts\activate.bat
if !errorlevel! neq 0 (
    echo [ERROR] Failed to activate virtual environment.
    pause
    exit /b 1
)
pip install -r requirements.txt
if !errorlevel! neq 0 (
    echo [ERROR] pip install failed. Check requirements.txt and your internet connection.
    pause
    exit /b 1
)
echo   ^> All dependencies installed.
echo.

REM --------------------------------------------------
REM STEP 4 : Create directory structure
REM --------------------------------------------------
echo [4/6] Creating directory structure...
if not exist "logs" mkdir logs
if not exist "storage\PDF" mkdir storage\PDF
if not exist "storage\Excel" mkdir storage\Excel
if not exist "storage\CSV" mkdir storage\CSV
if not exist "storage\Others" mkdir storage\Others
if not exist "storage\Errors" mkdir storage\Errors
if not exist "storage\Archive" mkdir storage\Archive
if not exist "backup\local_backup" mkdir backup\local_backup
echo   ^> Directories ready.
echo.

REM --------------------------------------------------
REM STEP 5 : Generate configuration file
REM --------------------------------------------------
echo [5/6] Setting up configuration...
if not exist "config.json" (
    if exist "sample_config.json" (
        copy sample_config.json config.json >nul
        echo   ^> config.json created from sample_config.json
    ) else (
        echo [WARNING] sample_config.json not found !
        echo   Creating minimal config.json...
        (
            echo { "_comment": "Email_Automation - Configuration"
            echo , "version": "1.0.0"
            echo , "outlook": { "profile_name": "Default", "inbox_folder": "Boîte de réception", "processed_folder": "Processed", "mark_as_read": true, "move_to_processed": true, "processed_folder_path": "storage/Archive" }
            echo , "shared_mailbox": { "name": "Fournisseurs Factures", "subfolder": "MECAHERS" }
            echo , "target_sender": { "email": "axapta@mecahers.fr", "name": "[NO-REPLY] MECAHERS axapta" }
            echo , "attachments": { "allowed_extensions": [".pdf", ".xlsx", ".xls"], "max_file_size_mb": 25, "rename_pattern": "{date}_{subject}_{filename}" }
            echo , "target_folders": { "seulement_fournisseurs": "Documents/Seulement_Fournisseurs_Factures", "avec_adnen_klai": "Documents/Avec_Adnen_KLAI", "fallback": "storage/Others" }
            echo , "storage": { "base_dir": "storage", "folders": { "PDF": "storage/PDF", "Excel": "storage/Excel", "CSV": "storage/CSV", "Others": "storage/Others", "Errors": "storage/Errors", "Archive": "storage/Archive" } }
            echo , "backup": { "enabled": true, "backup_dir": "backup/local_backup", "max_backup_age_days": 90, "preserve_structure": true }
            echo , "logging": { "app_log": "logs/app.log", "error_log": "logs/errors.log", "processed_csv": "logs/processed.csv", "max_log_size_mb": 10, "backup_count": 5 }
            echo , "scheduler": { "interval_minutes": 5, "run_on_startup": true }
            echo , "filters": { "sender_whitelist": [], "sender_blacklist": [], "subject_keyword_whitelist": [], "subject_keyword_blacklist": [] }
            echo , "duplicate_check": { "enabled": true, "method": "name_size_date", "use_hash": false } }
        ) > config.json
    )
) else (
    echo   ^> config.json already exists (keeping existing file)
)
echo.

REM --------------------------------------------------
REM STEP 6 : Summary and next steps
REM --------------------------------------------------
echo [6/6] Installation complete !
echo.
echo ========================================
echo   Email_Automation v1.0.0
echo   INSTALLATION SUCCESSFUL
echo ========================================
echo.
echo   Project location : %CD%
echo.
echo   NEXT STEPS :
echo.
echo   1. Edit config.json to set your preferences :
echo      notepad config.json
echo.
echo   2. Test the system (one-shot mode) :
echo      venv\Scripts\activate ^&^& python main.py --once
echo.
echo   3. Run continuous monitoring :
echo      venv\Scripts\activate ^&^& python main.py
echo.
echo   4. Schedule automatic execution :
echo      Right-click setup_task.ps1 ^> Run with PowerShell (Admin)
echo.
echo   To activate the virtual environment manually :
echo      venv\Scripts\activate
echo.
echo   For help : https://github.com/your-repo/Email_Automation
echo.
pause
