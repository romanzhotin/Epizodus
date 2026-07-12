import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///epizodus.db")
BACKUP_FILE = os.getenv("BACKUP_FILE", "backup.json")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
DEFAULT_LLM_MODEL = os.getenv("DEFAULT_LLM_MODEL")
