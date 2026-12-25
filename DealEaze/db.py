
import os
from pathlib import Path
from urllib.parse import quote_plus

import certifi
from dotenv import load_dotenv
from pymongo import MongoClient

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

username = quote_plus(os.getenv("MONGO_USERNAME", ""))
password = quote_plus(os.getenv("MONGO_PASSWORD", ""))
cluster = os.getenv("MONGO_CLUSTER", "")

if not username or not password or not cluster:
    raise ValueError("MongoDB configuration is incomplete.")

MONGO_URI = (
    f"mongodb+srv://{username}:{password}@{cluster}/"
    "?retryWrites=true&w=majority"
)

client = MongoClient(
    MONGO_URI,
    tls=True,
    tlsCAFile=certifi.where(),
    serverSelectionTimeoutMS=15000
)

db = client[os.getenv("MONGO_DB_NAME", "dealeaze_db")]
