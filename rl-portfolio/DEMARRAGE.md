# Démarrage sous Windows

1. Extrais le dossier complet. Ouvre-le dans VS Code, puis ouvre le terminal PowerShell à la racine, à côté de README.md.
2. Crée un environnement Python 3.12 et lance les tests avec ces commandes. Elles fonctionnent sans activation du terminal.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe control.py iomt
```

3. Consulte `runs/iomt-7/metrics.json`. Compare les fausses alertes et les événements manqués. Les valeurs sont des moyennes par épisode de 64 décisions.
4. Pour refaire les cinq expériences, lance `.\.venv\Scripts\python.exe reproduce.py`, puis `.\.venv\Scripts\python.exe summarize.py`. La variante DistilGPT-2 est facultative et détaillée dans le dossier reasoning.

## Partager sur GitHub

Crée un dépôt vide nommé `rl-portfolio` sans initialiser de README. Avec Git installé, exécute ces commandes depuis le dossier extrait après avoir remplacé TON_IDENTIFIANT par ton pseudo GitHub.

```powershell
git init -b main
git add .
git status
git commit -m "Add five reproducible reinforcement learning experiments"
git remote add origin https://github.com/TON_IDENTIFIANT/rl-portfolio.git
git push -u origin main
```

Avant le commit, vérifie que la liste contient le code et les résultats de référence. Les dossiers .venv et runs sont exclus par .gitignore. Choisis la visibilité souhaitée sur GitHub. Le dossier .github contient le workflow de tests.

Description suggérée en anglais

> Five CPU-friendly reinforcement learning experiments covering verifiable rewards, simulated IoMT alerts, wearable sampling, cooperative dispatch and edge energy management.
