# ROAR Timesheet Automation

Automate ROAR to generate two reports (Timesheet Report + Missing Timesheet Report), download them from Personal Vault, then build an Excel dashboard.

## Stack

- Python 3.11
- Playwright (sync)
- pandas
- openpyxl / XlsxWriter
- python-dotenv

## Quick start

```bash
pip install -r requirements.txt

# First run (UI automation + processing)
python main.py

# add optional
```

## Environment

Fill in .env file with credentials.

```env
PUBLICIS_ID=firstname.lastname@publicisgroupe.com
PUBLICIS_PASSWORD=********
PUBLICIS_USER_NAME=Firstname Lastname
ROAR_URL=https://roar.pub/marcel/timesheets
```

## Repo structure

```
roar_timesheet_project/
├─ main.py
├─ config/
│  └─ settings.py
├─ automation/
│  ├─ playwright_login.py
│  ├─ report_generation.py
│  └─ vault_navigation.py
├─ processing/
│  ├─ merge_timesheets.py
│  └─ generate_dashboard.py
├─ utils/
│  └─ file_handler.py
├─ data/
│  ├─ reports/
│  └─ outputs/
├─ credentials/
│  └─ user_profile/
├─ logs/
│  └─ execution.log
├─ .gitignore
└─ .env
```

## Examples of CLI flags to add (too complicated for automation purposes ?)

- `--process-only` : Skip Playwright; run pandas pipeline only.
- `--dry-run` : No clicks/downloads; log steps only.
- `--start-date YYYY-MM-DD` / `--end-date YYYY-MM-DD` : Custom date window.
- `--weeks-back N` : Compute start = today - N weeks (if dates not provided).
- `--missing-entities A,B,C` : HFM codes for Missing Timesheet Report.

## Notes

- Only one tab is created (single context / single page).
- login_to_roar(page) reads env vars internally.
- Dashboard sheets: timesheets, unsubmitted, not_approved, missing_timesheets with a Dashboard summary.
- Logs written to `logs/execution.log`.
