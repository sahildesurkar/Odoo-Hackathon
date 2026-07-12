import os
from pymongo import MongoClient
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017/")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "assetflow")

# Initialize MongoClient
client = MongoClient(MONGO_URI)
db = client[MONGO_DB_NAME]

print(f"[*] MongoDB Connected to database: {MONGO_DB_NAME}")
