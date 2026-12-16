from datetime import datetime, timezone
from bson import ObjectId
from pymongo.errors import DuplicateKeyError
from starlette.concurrency import run_in_threadpool

from app.schemas.user import (
    UserCreate,
    UserInDB,
    UserResponse,
    UserRole
)

from app.repositories.user import (
    create_user,
    email_exists
)

from app.utils.security import hash_password





class EmailAlreadyExistsError(Exception):
    pass


async def register_user(user: UserCreate) -> UserResponse:
    
    if await email_exists(user.email) :
        raise EmailAlreadyExistsError("Email is already registered")

    hashed_password = await run_in_threadpool(hash_password, user.password.get_secret_value())


    user_id = ObjectId()

    now = datetime.now(timezone.utc)

    db_user = UserInDB(
    _id=user_id,
    name=user.name,
    email=user.email,
    password_hash=hashed_password,
    phone=user.phone,
    role = UserRole.GENERATOR,
    account_type=user.account_type,
    is_active=True,
    created_at=now,
    updated_at=now,
    )

    user_document = db_user.model_dump(
        mode='python',
        by_alias=True
    )

    try:
        await create_user(user_document)

    except DuplicateKeyError as exc:
        raise EmailAlreadyExistsError("Email is already registered") from exc

    return UserResponse.model_validate(user_document)
