import asyncio
from bson import ObjectId
from datetime import datetime, timezone
from pymongo.errors import DuplicateKeyError
from uuid import uuid4
from app.database import client, db
from app.utils.security import hash_password

from app.repositories.user import (
    create_user,
    get_user_by_email,
    get_user_by_id,
    email_exists,
    create_user_indexes
)


user_data = {
    "name": "Test User",
    "email": f"test_{uuid4().hex}@example.com",
    "password_hash": hash_password("TestPassword123"),
    "phone": "9876543210",
    "role": "GENERATOR",
    "account_type": "HOUSEHOLD",
    "is_active": True,
    "created_at": datetime.now(timezone.utc),
    "updated_at": datetime.now(timezone.utc)
}

async def test_create_user(user_data: dict):
    user_id = await create_user(user_data)

    assert isinstance(user_id, ObjectId)

    print("PASS: create_user")

    return user_id


async def test_get_user_by_email(email: str):
    user = await get_user_by_email(email)

    # Write your assertions here
    assert user is not None
    assert user["email"] == email

    print("PASS: get_user_by_email")


async def test_get_user_by_id(user_id: ObjectId):
    user = await get_user_by_id(user_id)

    # Write your assertions 
    assert user is not None
    assert user['_id'] == user_id

    print("PASS: get_user_by_id")


async def test_email_exists(email: str):
    # Implement independently
    result =  await email_exists(email) 
    assert result is True
    print("PASS: email_exists")


async def test_nonexistent_email():
    email = f"missing_{uuid4().hex}@example.com"

    user = await get_user_by_email(email)

    assert user is None

    print("PASS: nonexistent_email")


async def test_nonexistent_id():
    user_id = ObjectId()
    user= await get_user_by_id(user_id)

    assert user is None
    print("PASS : nonexistent_id")


async def test_email_not_exists():
    email = f"missing_{uuid4().hex}@gmail.com"

    user = await email_exists(email)

    assert user is False

    print("PASS: nonexistent_email")


async def test_duplicate_email(user_data: dict):
    duplicate_data = user_data.copy()

    duplicate_data.pop("_id", None)

    try:
        await create_user(duplicate_data)

    except DuplicateKeyError:
        print("PASS: duplicate_email")

    else:
        raise AssertionError(
            "Duplicate email was accepted"
        )


async def main():

    if db.name != "test_ecocycle":
        raise RuntimeError("test must use test_ecocycle database")

    print("using database", db.name)
    try:
        await create_user_indexes()

        user_id = await test_create_user(user_data)

        await test_get_user_by_email(user_data["email"])
        await test_get_user_by_id(user_id)
        await test_email_exists(user_data["email"])
        await test_nonexistent_email()
        await test_nonexistent_id()
        await test_email_not_exists()
        await test_duplicate_email(user_data)

    finally:
        try:
            await db["users"].delete_many({
                "email": user_data["email"]
            })
        finally:
            await client.close()


if __name__ == "__main__":
    asyncio.run(main())