# HospitalRun Desktop

A Python desktop prototype for exploring hospital operations with fictional data. Inspired by [HospitalRun](https://github.com/HospitalRun/hospitalrun), this is an independent learning project.

## Run on Windows

Use Python 3.9 or later and the Microsoft Edge WebView2 Runtime. Open the project folder in VS Code and run these commands in the terminal.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe HospitalRunDesktop.py
```

The application opens in its own window. On first launch it generates sample records in `hospitalrun.sqlite3` beside the script. For subsequent runs, repeat only the last command.

## Try a workflow

1. Register a fictional patient under **Patients**.
2. Book a visit under **Appointments**. Try booking the same doctor at the same time to see the conflict check.
3. Admit the patient to a free bed in **IPD Management** and check the occupancy figure on the dashboard.
4. Mark the admission as discharged and check the available bed count again.

The dashboard also tracks emergency cases, outpatient queues, surgeries and billing. The laboratory, radiology, pharmacy and inventory screens support record management and CSV exports.

## Implementation and limits

Python serves an embedded HTML, CSS and JavaScript interface over localhost. pywebview displays it in a desktop window. SQLite stores a JSON snapshot with a revision number to detect conflicting saves.

**Use fictional data only.** This prototype has no user authentication or clinical audit trail. Keep local databases and exported records out of Git.
