from config.settings import ROAR_URL, IDENTIFIANT, PASSWORD, USER_NAME

def login_to_roar(page):
    print("Connexion à ROAR...")
    page.goto(ROAR_URL, timeout=60000)

    try:
        page.wait_for_selector('input[type="email"]', timeout=5000)
        page.fill('input[type="email"]', IDENTIFIANT)
        page.click('input[type="submit"]')
    except:
        pass

    page.wait_for_selector('input[type="password"]', timeout=15000)
    page.fill('input[type="password"]', PASSWORD)
    page.click('input[type="submit"]')

    page.wait_for_selector(f"text={USER_NAME}", timeout=60000)
    print("Connexion réussie.")
