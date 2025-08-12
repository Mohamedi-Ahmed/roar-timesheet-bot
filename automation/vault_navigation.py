from config.settings import USER_NAME, REPORTS_DIR

def navigate_to_personal_vault(page):
    user_btn = page.locator(f"button:has-text('{USER_NAME}')")
    user_btn.wait_for(state="visible", timeout=10000)
    user_btn.click()

    page.locator("text=Mes informations").first.click()
    page.wait_for_load_state("networkidle")

def download_top_two_from_vault(page):
    links = page.locator("a:has-text('Timesheet Report')")
    links.first.wait_for(state="visible", timeout=10000)

    count = links.count()
    to_click = min(2, count)

    for i in range(to_click):
        links.nth(i).click()
        page.wait_for_load_state("networkidle")
        with page.expect_download() as dl:
            page.locator("text=Download").first.click()
        download = dl.value
        download_path = str(REPORTS_DIR / download.suggested_filename)
        download.save_as(download_path)
        page.go_back()
        page.wait_for_load_state("networkidle")
        print(f"Téléchargé: {download_path}")
