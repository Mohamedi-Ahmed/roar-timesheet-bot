# ROAR Timesheet Automation

Automate ROAR (Publicis) to generate two reports (Timesheet Report + Missing Timesheet Report),
download them from Personal Vault, then build an Excel dashboard with pivots.

## Stack
- Python 3.11
- Playwright (sync)
- pandas
- openpyxl / XlsxWriter
- python-dotenv

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate   # (Windows: .venv\Scripts\activate)
pip install -r requirements.txt

# First run (UI automation + processing)
python main.py

# Processing only (use already-downloaded reports in data/reports)
python main.py --process-only

# Optional flags
python main.py --dry-run --weeks-back 10 --missing-entities FR2927,FR8518,FR7979
python main.py --start-date 2025-05-31 --end-date 2025-08-11
```

## Environment

Copy `.env.example` to `.env` and fill in credentials.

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
└─ .env
```

## CLI flags

- `--process-only` : Skip Playwright; run pandas pipeline only.
- `--dry-run` : No clicks/downloads; log steps only.
- `--start-date YYYY-MM-DD` / `--end-date YYYY-MM-DD` : Custom date window.
- `--weeks-back N` : Compute start = today - N weeks (if dates not provided).
- `--missing-entities A,B,C` : HFM codes for Missing Timesheet Report.

## Notes

- Only one tab is created (single context / single page).
- `login_to_roar(page)` reads env vars internally.
- Dashboard sheets: `timesheets`, `unsubmitted`, `not_approved`, `missing_timesheets` with a `Dashboard` summary.
- Logs written to `logs/execution.log`.
