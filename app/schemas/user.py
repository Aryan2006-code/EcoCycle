from datetime import datetime, timezone
from enum import Enum
from bson import ObjectId
from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    field_validator,
    ConfigDict,
    model_validator,
    ValidationError,
    AwareDatetime,
    SecretStr,
)


class UserRole(str, Enum):
    GENERATOR = "GENERATOR"
    RECYCLER = "RECYCLER"
    ADMIN = "ADMIN"


class AccountType(str, Enum):
    HOUSEHOLD = "HOUSEHOLD"
    BUSINESS = "BUSINESS"


class UserCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: SecretStr = Field(..., min_length=8, max_length=100)
    phone: str = Field(..., pattern=r"^[6-9][0-9]{9}$")
    account_type: AccountType

    @field_validator("account_type", mode="before")
    @classmethod
    def normalize_account_type(cls, value):
        if isinstance(value, str):
            return value.strip().upper()
        return value

    @field_validator("name", mode="before")
    @classmethod
    def normalize_name(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value):
        if isinstance(value, str):
            return value.strip().lower()
        return value

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value):
        if isinstance(value, str):
            return value.strip().lower()
        return value


class UserLogin(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: SecretStr = Field(..., min_length=8)


class UserInDB(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    id: ObjectId = Field(alias="_id")
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password_hash: str
    phone: str = Field(pattern=r"^[6-9][0-9]{9}$")
    role: UserRole
    account_type: AccountType | None = None
    is_active: bool
    created_at: AwareDatetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: AwareDatetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @model_validator(mode="after")
    def check_eligibility(self):
        if self.role is UserRole.GENERATOR:
            if self.account_type is None:
                raise ValueError("Generator must have an account type")
        elif self.account_type is not None:
            raise ValueError("Only generator can have an account type")

        return self

    @field_validator("created_at", "updated_at", mode="after")
    @classmethod
    def ensure_utc(cls, value):
        return value.astimezone(timezone.utc)

    @field_validator("name", mode="before")
    @classmethod
    def normalize_name(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value):
        if isinstance(value, str):
            return value.strip().lower()
        return value


class UserResponse(BaseModel):
    id: str = Field(validation_alias="_id")
    name: str
    email: EmailStr
    phone: str
    role: UserRole
    account_type: AccountType | None
    created_at: AwareDatetime

    @field_validator("id", mode="before")
    @classmethod
    def id_to_str(cls, value):
        if isinstance(value, ObjectId):
            return str(value)
        return value
