from dotenv import load_dotenv
import os

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME")


if not MONGO_URI :
    raise RuntimeError("MONGO_URI is not set in the environment variables.")
if not DB_NAME:
    raise RuntimeError("DB_NAME is not set in the environment variables.")