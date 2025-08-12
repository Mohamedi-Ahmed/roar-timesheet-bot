from config.settings import DATE_FROM, DATE_TO, HFM_ENTITIES_MISSING

def _fill_dates(page, from_selector, to_selector, fmt="%d/%m/%Y"):
    page.fill(from_selector, DATE_FROM.strftime(fmt))
    page.fill(to_selector, DATE_TO.strftime(fmt))

def open_menu_item(page, label_text):
    btn = page.locator("span.nav-txt", has_text=label_text).first.locator("..")
    btn.wait_for(state="visible", timeout=15000)
    btn.click()
    page.wait_for_load_state("networkidle")

def generate_timesheet_report(page):
    open_menu_item(page, "Timesheet Report")
    _fill_dates(page, "input[placeholder='Date effective from']", "input[placeholder='Date effective to']")
    try:
        page.locator("div:has(label:has-text('HFM Entities')) button").click()
        page.locator("li:has-text('Select All')").click()
        page.keyboard.press("Escape")
    except:
        pass
    page.locator("button:has-text('Generate Report')").click()
    page.wait_for_timeout(3000)
    print("Timesheet Report généré.")

def generate_missing_timesheet_report(page):
    open_menu_item(page, "Missing Timesheet Report")
    _fill_dates(page, "input[placeholder='Date effective from']", "input[placeholder='Date effective to']")
    try:
        page.locator("div:has(label:has-text('HFM Entities')) button").click()
        for ent in HFM_ENTITIES_MISSING:
            page.locator(f"li:has-text('{ent}')").first.click()
        page.keyboard.press("Escape")
    except:
        pass
    page.locator("button:has-text('Generate Report')").click()
    page.wait_for_timeout(3000)
    print("Missing Timesheet Report généré.")
