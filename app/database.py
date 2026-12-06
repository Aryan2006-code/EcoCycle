import certifi
from pymongo import MongoClient
from .config import MONGO_URI, DB_NAME

client = MongoClient(MONGO_URI,
                     tlsCAFile = certifi.where(),
                     serverSelectionTimeoutMS = 5000)
db =client[DB_NAME]

def check_connection():
    client.admin.command("ping")
    print("Connected successfully")
        
