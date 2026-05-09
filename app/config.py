from dotenv import load_dotenv
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env_path = os.path.join(BASE_DIR, ".env")

load_dotenv(dotenv_path=env_path)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")  # ✅ ADD THIS

if not GROQ_API_KEY:
    raise ValueError("❌ GROQ_API_KEY not found")

print("✅ GROQ_API_KEY loaded successfully")
print("✅ MODEL:", GROQ_MODEL)