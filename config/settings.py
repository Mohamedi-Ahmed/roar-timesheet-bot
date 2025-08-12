import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
from pathlib import Path

load_dotenv()

IDENTIFIANT = os.getenv("PUBLICIS_ID")
PASSWORD = os.getenv("PUBLICIS_PASSWORD")
USER_NAME = os.getenv("PUBLICIS_USER_NAME")

ROAR_URL = "https://roar.pub/marcel/timesheets"

ROOT = Path(__file__).resolve().parents[1]
USER_PROFILE_PATH = str(ROOT / "credentials" / "user_profile")

DATA_DIR = ROOT / "data"
REPORTS_DIR = DATA_DIR / "reports"
OUTPUTS_DIR = DATA_DIR / "outputs"
LOGS_DIR = ROOT / "logs"

REPORTS_DIR.mkdir(parents=True, exist_ok=True)
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)

HFM_ENTITIES_MISSING = ["FR2927", "FR8518", "FR7979"]
WEEKS_BACK = 10
DATE_TO = datetime.today()
DATE_FROM = DATE_TO - timedelta(weeks=WEEKS_BACK)
