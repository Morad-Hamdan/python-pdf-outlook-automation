<#
.SYNOPSIS
    Configure Email_Automation comme tâche planifiée Windows.

.DESCRIPTION
    Crée une tâche planifiée qui exécute main.py à intervalles réguliers.
    À exécuter en tant qu'Administrateur.
#>

$TaskName = "Email_Automation"
$ScriptPath = "C:\Email_Automation\main.py"
$WorkingDir = "C:\Email_Automation"
$PythonExe = "python.exe"

# Vérifier les prérequis
if (-not (Test-Path -LiteralPath $ScriptPath)) {
    Write-Error "Introuvable : $ScriptPath"
    exit 1
}

# Vérifier les droits admin
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Warning "Exécutez ce script en tant qu'Administrateur pour créer la tâche planifiée."
}

# Action : lancer python main.py
$Action = New-ScheduledTaskAction -Execute $PythonExe `
    -Argument "`"$ScriptPath`"" `
    -WorkingDirectory $WorkingDir

# Déclencheur : toutes les 5 minutes, à partir de maintenant, pour toujours
$Trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 5) -RepetitionDuration (New-TimeSpan -Days 3650)

# Options avancées
$Settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -ExecutionTimeLimit (New-TimeSpan -Hours 1) `
    -RestartCount 3 `
    -RestartInterval (New-TimeSpan -Minutes 1)

# Principal : SYSTEM pour fonctionnement sans session utilisateur
$Principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest

# Enregistrer la tâche
try {
    Register-ScheduledTask -TaskName $TaskName `
        -Action $Action `
        -Trigger $Trigger `
        -Settings $Settings `
        -Principal $Principal `
        -Force -ErrorAction Stop

    Write-Host "Tâche '$TaskName' créée avec succès." -ForegroundColor Green
    Write-Host "  Action    : $PythonExe `"$ScriptPath`"" -ForegroundColor Gray
    Write-Host "  Intervalle : 5 minutes" -ForegroundColor Gray
    Write-Host "  Principal : SYSTEM" -ForegroundColor Gray
} catch {
    Write-Error "Échec création tâche : $_"
    exit 1
}

# Option : forcer une exécution immédiate
$runNow = Read-Host "Lancer la tâche immédiatement ? (O/N)"
if ($runNow -eq "O") {
    Start-ScheduledTask -TaskName $TaskName
    Write-Host "Tâche démarrée." -ForegroundColor Green
}

Write-Host ""
Write-Host "Pour désactiver : Disable-ScheduledTask -TaskName '$TaskName'" -ForegroundColor Yellow
Write-Host "Pour supprimer  : Unregister-ScheduledTask -TaskName '$TaskName' -Confirm:`$false" -ForegroundColor Yellow
