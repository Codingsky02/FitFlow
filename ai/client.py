
import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("API_KEY")

if not API_KEY:
    raise RuntimeError("Gemini API key missing. Check API_KEY in .env")

client = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.5-flash-lite"
