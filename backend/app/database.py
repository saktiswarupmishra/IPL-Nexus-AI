"""
IPL Intelligence Hub - Database Connection (Motor async driver)
"""
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import get_settings

settings = get_settings()

client: AsyncIOMotorClient = None
db = None


async def connect_db():
    """Connect to MongoDB"""
    global client, db
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.DATABASE_NAME]

    # Create indexes
    await db.users.create_index("email", unique=True)
    await db.users.create_index("username", unique=True)
    await db.matches.create_index("match_id", unique=True)
    await db.matches.create_index("season")
    await db.matches.create_index("venue")
    await db.deliveries.create_index([("match_id", 1), ("inning", 1), ("over", 1), ("ball", 1)])
    await db.deliveries.create_index("striker")
    await db.deliveries.create_index("bowler")
    await db.players.create_index("name", unique=True)
    await db.predictions.create_index("match_id")
    await db.recommendations.create_index("user_id")
    await db.chat_history.create_index("user_id")

    print(f"[OK] Connected to MongoDB: {settings.DATABASE_NAME}")
    return db


async def close_db():
    """Close MongoDB connection"""
    global client
    if client:
        client.close()
        print("[CLOSED] MongoDB connection closed")


def get_db():
    """Get database instance"""
    return db
