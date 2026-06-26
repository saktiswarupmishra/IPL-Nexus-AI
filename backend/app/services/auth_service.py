"""
IPL Intelligence Hub - Auth Service
"""
from app.database import get_db
from app.utils.security import hash_password, verify_password, create_access_token
from app.utils.helpers import now_utc, serialize_doc
from app.models.user import UserRegister, UserLogin


async def register_user(user_data: UserRegister) -> dict:
    """Register a new user"""
    db = get_db()

    # Check existing user
    existing = await db.users.find_one({
        "$or": [{"email": user_data.email}, {"username": user_data.username}]
    })
    if existing:
        if existing.get("email") == user_data.email:
            raise ValueError("Email already registered")
        raise ValueError("Username already taken")

    # Create user
    user_doc = {
        "username": user_data.username,
        "email": user_data.email,
        "password_hash": hash_password(user_data.password),
        "role": "user",
        "created_at": now_utc(),
        "last_login": None,
    }

    result = await db.users.insert_one(user_doc)
    user_doc["_id"] = result.inserted_id

    # Generate token
    token = create_access_token({
        "sub": str(result.inserted_id),
        "email": user_data.email,
        "username": user_data.username,
        "role": "user"
    })

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": str(result.inserted_id),
            "username": user_data.username,
            "email": user_data.email,
            "role": "user",
            "created_at": user_doc["created_at"].isoformat()
        }
    }


async def login_user(login_data: UserLogin) -> dict:
    """Authenticate a user"""
    db = get_db()

    user = await db.users.find_one({"email": login_data.email})
    if not user:
        raise ValueError("Invalid email or password")

    if not verify_password(login_data.password, user["password_hash"]):
        raise ValueError("Invalid email or password")

    # Update last login
    await db.users.update_one(
        {"_id": user["_id"]},
        {"$set": {"last_login": now_utc()}}
    )

    # Generate token
    token = create_access_token({
        "sub": str(user["_id"]),
        "email": user["email"],
        "username": user["username"],
        "role": user.get("role", "user")
    })

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": str(user["_id"]),
            "username": user["username"],
            "email": user["email"],
            "role": user.get("role", "user"),
            "created_at": user["created_at"].isoformat() if user.get("created_at") else None
        }
    }


async def get_user_profile(user_id: str) -> dict:
    """Get user profile"""
    db = get_db()
    from bson import ObjectId
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise ValueError("User not found")
    return serialize_doc(user)
