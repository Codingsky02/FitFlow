
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

APP_NAME = "FitFlow"
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

DB_URL = os.getenv("DB_URL")

API_BASE_URL = os.getenv(
    "FITFLOW_API_BASE_URL",
    "https://fitflow-api-jt0z.onrender.com/api/v1"
).rstrip("/")

API_TIMEOUT = 60.0
