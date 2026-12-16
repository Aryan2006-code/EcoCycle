import asyncio

from uuid import uuid4
from bson import ObjectId
from pydantic import ValidationError

from app.database import db, client

from app.schemas.user import (
    UserCreate,
    UserResponse,
    UserRole,
    AccountType
)

from app.services.auth import (
    register_user,
    EmailAlreadyExistsError
)

from app.repositories.user import (
    get_user_by_email,
    create_user_indexes
)

from app.utils.security import verify_password

from datetime import datetime,timedelta

user_data = {
    "name": "Test User",
    "email": f"test_{uuid4().hex}@example.com",
    "password": "TestPassword123",
    "phone": "9876543210",
    "account_type": "HOUSEHOLD"
}

async def test_register_user(user_data:dict) ->UserResponse :

    user = UserCreate(**user_data)

    response =await register_user(user)

    assert ObjectId.is_valid(response.id)

    assert user.name == response.name

    assert user.email == response.email

    print("registration test passed !")

    return response


async def test_duplicate_registration(user_data: dict):

    user = UserCreate(**user_data)

    try:
        await register_user(user)

    except EmailAlreadyExistsError:
        print("PASS: duplicate registration")

    else:
        raise AssertionError(
            "Duplicate registration was accepted"
        )
    


async def test_stored_password(user_data: dict):

    stored_user = await get_user_by_email(
        user_data["email"]
    )

    # Write your assertions here
    assert stored_user is not None
    assert "password" not in stored_user
    assert "password_hash" in stored_user
    assert user_data["password"] != stored_user["password_hash"]
    assert verify_password(
        user_data["password"],
        stored_user["password_hash"]
    ) is True

    print("password verification passed !!")

async def test_default_role(email: str):
    stored_user = await get_user_by_email(
            email
        )
    assert stored_user is not None
    assert stored_user['role'] == UserRole.GENERATOR.value

    print("user role checked (test passed) !!")


async def test_account_status(email: str):
    stored_user = await get_user_by_email(
                email
            )
    assert stored_user is not None

    assert stored_user["is_active"] is True

    print("account status test passed !!")


def test_safe_response(response: UserResponse):
    response_data = response.model_dump()
    assert "password" not in response_data
    assert "password_hash" not in response_data
    print("PASS: safe response")


def test_admin_registration(user_data: dict):
    admin_data = user_data.copy()
    admin_data["role"] = "ADMIN"

    try:
        UserCreate(**admin_data)

    except ValidationError as exc:
        assert any(
            error["loc"] == ("role",)
            and error["type"] == "extra_forbidden"
            for error in exc.errors()
        )

        print("PASS: admin registration restriction")

    else:
        raise AssertionError(
            "Admin role was accepted in public registration"
        )



business_data = user_data.copy()

business_data["email"] = f"test_{uuid4().hex}@example.com"

business_data["account_type"] = "BUSINESS"


async def test_business_registration(business_data: dict):
    user = UserCreate(**business_data)

    response = await register_user(user)

    stored_user = await get_user_by_email(user.email)

    assert stored_user is not None
    assert response.account_type == AccountType.BUSINESS
    assert stored_user["account_type"] == AccountType.BUSINESS.value

    assert stored_user["role"] == UserRole.GENERATOR.value

    print("business sucesfull")
    
async def test_timestamps(email: str):
    stored_user = await get_user_by_email(
                email
            )

    assert stored_user is not None
    created_at = stored_user["created_at"]
    updated_at = stored_user["updated_at"]

    assert isinstance(created_at, datetime)
    assert isinstance(updated_at, datetime)

    assert created_at.utcoffset() == timedelta(0)
    assert updated_at.utcoffset() == timedelta(0)

    assert created_at == updated_at

    print("PASS: timestamps")




async def main():

    if db.name != "test_ecocycle":
        raise RuntimeError("test must use test_ecocycle database")

    print("using database", db.name)
    try:
        await create_user_indexes()
        response = await test_register_user(user_data)
        await test_duplicate_registration(user_data)
        await test_stored_password(user_data)
        await test_default_role(user_data["email"])
        await test_account_status(user_data["email"])
        test_safe_response(response)
        test_admin_registration(user_data)
        await test_business_registration(business_data)
        await test_timestamps(user_data["email"])

    finally:

        try:
            await db["users"].delete_many({
                "email": {
                    "$in": [
                        user_data["email"],
                        business_data["email"]
                    ]
                }
            })
        finally:
            await client.close()


if __name__ == "__main__":
    asyncio.run(main())