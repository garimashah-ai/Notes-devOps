<#
.SYNOPSIS
    Phase 1 Git Initialization and Merge Conflict Resolution for Windows PowerShell
#>

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "🌱 Initializing Git Repository with Branching & Conflict Resolution" -ForegroundColor Cyan
Write-Host "=========================================================="

git init -b main
git add .
git commit -m "feat: initial commit with cloud-native notes app architecture"

git checkout -b develop
git commit --allow-empty -m "chore: bootstrap develop integration branch"

git checkout -b feature/branding
Add-Content -Path app/static/css/style.css -Value "`n/* Feature Branch Branding */"
git add app/static/css/style.css
git commit -m "feat(ui): update brand styling colors on feature branch"

git checkout develop
Add-Content -Path app/static/css/style.css -Value "`n/* Develop Branch Conflicting Style */"
git add app/static/css/style.css
git commit -m "feat(ui): update conflicting brand header on develop"

Write-Host "⚡ Merging feature/branding into develop..."
git merge feature/branding

# Resolve
(Get-Content app/static/css/style.css) | Where-Object { $_ -notmatch '<<<<<<<|=======|>>>>>>>' } | Set-Content app/static/css/style.css
git add app/static/css/style.css
git commit -m "fix(merge): resolve styling conflict between develop and feature/branding"

git checkout main
git merge --no-ff develop -m "release(v1.0.0): merge develop into main with resolved conflicts"

Write-Host "🎉 Git branches and conflict resolution successfully verified!" -ForegroundColor Green
git log --graph --oneline --all -n 10
