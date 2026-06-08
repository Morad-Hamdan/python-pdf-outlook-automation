# Changelog

## [1.0.0] - 2026-05-13

### Added
- Ciblage d'une boîte partagée Outlook (Fournisseurs Factures > MECAHERS)
- Filtre par expéditeur cible (axapta@mecahers.fr)
- Routage des pièces jointes selon le champ `To` :
  - "Fournisseurs Factures" seul → `Seulement_Fournisseurs_Factures`
  - "Fournisseurs Factures" + "Adnen KLAI" → `Avec_Adnen_KLAI`
- Formats autorisés restreints : .pdf, .xlsx, .xls uniquement
- Architecture portable : aucun chemin codé en dur
- Dossiers `Documents/` créés automatiquement
- Script d'installation (install.bat) avec génération de config
- Script tâche planifiée (setup_task.ps1) avec chemin dynamique
- Barre de progression dans les logs
- Documentation complète en français
- Licence MIT
