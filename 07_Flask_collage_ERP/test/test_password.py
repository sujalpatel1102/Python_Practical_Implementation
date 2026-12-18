from app.security.password_utils import (
    hash_password,
    verify_password
)


password = "Rahul@12345"

# Generate hash
hashed = hash_password(password)

print("Original password:", password) 
print("Generated hash:", hashed)

# Correct password
print(
    "Correct password:",
    verify_password(password, hashed)
)

# Incorrect password
print(
    "Incorrect password:",
    verify_password("WrongPassword", hashed)
)