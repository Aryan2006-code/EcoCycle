from app.schemas.user import(
    UserCreate,
    UserInDB,
    UserResponse
)
from bson import ObjectId
from pydantic import ValidationError


      
external_data = {
    "name": "aryan",
    "email" : "aryan@example.com",
    "password" : "12345678",
    "phone" : "9765432109",
    "account_type" : "household"
}

db_data={
    "_id": ObjectId(),
    "name": "aryan",
    "email": "Aryan@example.com",
    "password_hash": "hashed_password",
    "phone": "9765432109",
    "role": "GENERATOR",
    "account_type": "HOUSEHOLD",
    "is_active": True
}


user = UserCreate(**external_data)  

# print(user.email)  

print(user.model_dump( mode = "json" , exclude={"password"}))  


try:
    db_user = UserInDB(**db_data)  
    print(db_user.model_dump(by_alias=True))


    response = UserResponse(**db_user.model_dump(by_alias=True))
    print(response.model_dump(mode="json"))

except ValidationError as e:
    print("Validation error:", e)

