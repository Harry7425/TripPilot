from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DB_DIR = ROOT / "database"
DB_PATH = DB_DIR / "trippilot.db"
DATA_PATH = DATA_DIR / "sample_travel_data.csv"
PREFERENCES = ["Nature", "Adventure", "Sightseeing", "Relaxation", "Culture", "Food", "Shopping"]
CURRENCY = "₹"
