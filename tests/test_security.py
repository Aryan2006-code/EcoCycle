from app.utils.security import (
    hash_password ,
    verify_password
    )

password = "12345678"

hash1= hash_password(password)
hash2= hash_password(password)

assert hash1.startswith("$argon2id$")
assert hash1 != password
assert hash1 != hash2

assert verify_password(password , hash1)
assert verify_password(password , hash2)
assert verify_password("sdfgh",hash1)


print("tesh completed !!")