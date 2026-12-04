
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

APP_NAME = "FitFlow"
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

DB_URL = os.getenv("DB_URL")
