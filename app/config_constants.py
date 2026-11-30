from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_NAME = "module29.db"
DATABASE = BASE_DIR.joinpath(DB_NAME)
DB_FOR_FLASK = f"sqlite:///{DATABASE.as_posix()}"


VERSION = "v1"
BASE_URL = f"/api/{VERSION}"
DEBUG = True
PORT = 5001
