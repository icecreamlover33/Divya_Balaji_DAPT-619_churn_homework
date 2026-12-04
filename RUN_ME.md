# Local completion checklist (not part of the report)

Open this folder in VS Code. In its terminal use Python 3.12 if available.

1. `python -m venv .venv`
2. Activate in PowerShell: `.venv\Scripts\Activate.ps1` (Git Bash: `source .venv/Scripts/activate`; Mac/Linux: `source .venv/bin/activate`). If activation is blocked, use `.venv\Scripts\python.exe` in place of python on Windows.
3. `python -m pip install -r requirements.txt` (if TabICL fails, install the other packages separately).
4. `python -m pytest -v` (expected raw data failures; paste actual output in README).
5. `python src/explore.py` (paste actual lazy plan, verify the tables).
7. `python src/train.py --skip-tabicl` (saves a working logistic model before potentially slow TabICL training).
8. `python src/train.py --only-tabicl` (or use Colab following professor's instructions, retaining folder paths). Record actual scores and times from both runs.
9. `python src/app.py` then open the local URL. Submit default inputs; capture prediction as screenshots/prediction.png. Set monthly charges to -5, submit, capture error as screenshots/error.png.
10. Finish README: name, actual results, model choice, optimization. Ensure selected model matches saved model. Commit and push to your own public repository.

Suggested meaningful commits: setup and data; cleaning and tests; Polars analysis; model training and saved model; app and final README/screenshots. Do not commit .venv. Remove this checklist before submission if desired.
