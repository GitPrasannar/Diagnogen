import os
from pathlib import Path
BASE = Path(__file__).resolve().parents[1]
DB_PATH = Path(os.getenv("DIAGNOGEN_DB", BASE / "diagnogen.db"))
JWT_SECRET = os.getenv("DIAGNOGEN_JWT_SECRET", "change-me-in-production-please-32b")
JWT_TTL_MIN = int(os.getenv("DIAGNOGEN_JWT_TTL_MIN", "30"))
MAX_TEXT_CHARS = 1000
MIN_TEXT_CHARS = 3
RATE_LIMIT_PER_MIN = int(os.getenv("DIAGNOGEN_RATE_LIMIT", "60"))
