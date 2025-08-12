import os
import logging
from dotenv import load_dotenv
from pathlib import Path
from playwright.sync_api import sync_playwright

from config.settings import USER_PROFILE_PATH, REPORTS_DIR, OUTPUTS_DIR
from automation.playwright_login import login_to_roar
from automation.report_generation import generate_timesheet_report, generate_missing_timesheet_report
from automation.vault_navigation import navigate_to_personal_vault, download_top_two_from_vault
from processing.merge_timesheets import load_reports, merge_missing_with_ts
from processing.generate_dashboard import generate_pivot_tables, export_dashboard

logging.basicConfig(
    filename=str(Path("logs") / "execution.log"),
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s - %(message)s'
)

def run_automation():
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(USER_PROFILE_PATH, headless=False)
        page = browser.pages[0] if browser.pages else browser.new_page()

        login_to_roar(page)
        generate_timesheet_report(page)
        generate_missing_timesheet_report(page)
        navigate_to_personal_vault(page)
        download_top_two_from_vault(page)

        browser.close()

def run_processing():
    excel_files = sorted(REPORTS_DIR.glob("*.xlsx"), key=os.path.getmtime, reverse=True)
    if len(excel_files) < 2:
        raise RuntimeError("Deux fichiers XLSX sont attendus dans data/reports/")

    ts_path, mts_path = excel_files[0], excel_files[1]
    ts_df, mts_df = load_reports(ts_path, mts_path)
    merged = merge_missing_with_ts(ts_df, mts_df)
    tcd_missing, tcd_not_approved, tcd_unsubmitted = generate_pivot_tables(ts_df, merged)
    export_dashboard(ts_df, tcd_missing, tcd_not_approved, tcd_unsubmitted, OUTPUTS_DIR)

def main():
    load_dotenv()
    #run_automation()
    run_processing()
    print("Terminé.")

if __name__ == "__main__":
    main()
