#!/bin/bash
# ==============================================================================
# Phase 1: Git Repository Setup & Conflict Merge Demonstration Script
# Automatically creates branches, commits, introduces a conflict, and resolves it
# ==============================================================================

set -euo pipefail

echo "=========================================================="
echo "🌱 Initializing Git Repository with Branching & Merge Strategy"
echo "=========================================================="

# 1. Initialize Git Repo
git init -b main

# 2. Commit initial files to main
git add .
git commit -m "feat: initial commit with cloud-native notes app architecture"

# 3. Create develop branch
git checkout -b develop
git commit --allow-empty -m "chore: bootstrap develop integration branch"

# 4. Feature Branch A: feature/custom-styling
git checkout -b feature/branding
echo "// Brand Color Primary Theme A" >> app/static/css/style.css
git add app/static/css/style.css
git commit -m "feat(ui): update brand styling colors on feature branch"

# 5. Return to develop and make a conflicting edit
git checkout develop
echo "// Conflicting Brand Theme B on Develop" >> app/static/css/style.css
git add app/static/css/style.css
git commit -m "feat(ui): update conflicting brand header on develop"

# 6. Merge feature/branding into develop (triggers conflict)
echo "⚡ Merging feature/branding into develop (Demonstrating merge conflict)..."
git merge feature/branding || true

# 7. Resolve conflict cleanly
echo "🛠️ Resolving conflict cleanly in app/static/css/style.css..."
sed -i '/<<<<<<</d' app/static/css/style.css
sed -i '/=======/d' app/static/css/style.css
sed -i '/>>>>>>>/d' app/static/css/style.css

git add app/static/css/style.css
git commit -m "fix(merge): resolve styling conflict between develop and feature/branding"

# 8. Merge develop into main
git checkout main
git merge --no-ff develop -m "release(v1.0.0): merge develop into main with resolved conflicts"

echo "=========================================================="
echo "🎉 Git Repository and Conflict Merge Completed Successfully!"
echo "Branch history tree:"
git log --graph --oneline --all -n 10
echo "=========================================================="
