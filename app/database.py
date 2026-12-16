import certifi
from pymongo import AsyncMongoClient
from .config import MONGO_URI, DB_NAME

client = AsyncMongoClient(
    MONGO_URI, 
    tlsCAFile=certifi.where(), 
    serverSelectionTimeoutMS=5000,
    tz_aware=True
)
db = client[DB_NAME]


async def check_connection():
    await client.admin.command("ping")
    print("Connected successfully")
