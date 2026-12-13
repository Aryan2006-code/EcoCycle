from app.database import db
from bson import ObjectId

users_collection = db["users"]

async def create_user(user_data: dict) -> ObjectId:

    data = await users_collection.insert_one(user_data)

    return data.inserted_id



async def get_user_by_email(email: str) -> dict | None:

    return await users_collection.find_one({"email": email})



async def get_user_by_id(user_id: ObjectId) -> dict | None:
    return await users_collection.find_one({"_id": user_id})
    


async def email_exists(email: str) -> bool:

    return await get_user_by_email(email) is not None

async def create_user_indexes() -> None:
    await users_collection.create_index(
    "email",
    unique=True
    )
