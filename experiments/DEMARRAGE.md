# Windows start guide

1. Extract the full folder. Open it in VS Code, then open a PowerShell terminal at the root, next to README.md.
2. Create a Python 3.12 environment and run the tests with these commands. They work without activating the terminal.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe control.py iomt
```

3. Open `runs/iomt-7/metrics.json`. Compare false alarms and missed events. The values are averages per episode of 64 decisions.
4. To rerun the five experiments, run `.\.venv\Scripts\python.exe reproduce.py`, then `.\.venv\Scripts\python.exe summarize.py`. The DistilGPT-2 variant is optional and documented in the reasoning folder.

## Share on GitHub

Create an empty repository named `rl-nexus-research-lab` without initializing a README. With Git installed, run these commands from the extracted folder after replacing YOUR_USERNAME with your GitHub username.

```powershell
git init -b main
git add .
git status
git commit -m "Add five reproducible reinforcement learning experiments"
git remote add origin https://github.com/YOUR_USERNAME/rl-nexus-research-lab.git
git push -u origin main
```

Before the commit, check that the list contains the code and the reference results. The `.venv` and `runs` folders are excluded by `.gitignore`. Choose the visibility you want on GitHub. The `.github` folder contains the test workflow.

Suggested description:

> Interactive reinforcement-learning research lab with five reproducible CPU experiments, a React interface, a FastAPI backend, and versioned results.
