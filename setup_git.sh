#!/usr/bin/env bash
# Creates a clean Conventional Commits history. Run once, from the repo folder.
set -e
git init -b main
git add .gitignore requirements.txt && git commit -m "chore: scaffold project with gitignore and requirements"
git add data scripts && git commit -m "feat(data): add raw dataset, cleaning script and cleaned CSV"
git add utils.py && git commit -m "feat(utils): add data loading, filtering, KPI and insight helpers"
git add app.py && git commit -m "feat(app): add dashboard with filters, KPI cards and Plotly visuals"
git add .streamlit && git commit -m "style(theme): add custom Streamlit theme"
git add README.md && git commit -m "docs: add README with run and deploy instructions"
git log --oneline
