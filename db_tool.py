import os
from pymongo import MongoClient
from pymongo.server_api import ServerApi
from models import Prospect
from dotenv import load_dotenv

load_dotenv()
# -------------------------------
# MongoDB Atlas Connection Setup
# -------------------------------

# Get connection URI from env or hardcode temporarily
MONGO_URI = os.getenv("MONGO_URI")

# Create Mongo client with stable API version
client = MongoClient(MONGO_URI, server_api=ServerApi("1"))

# Test connection
try:
    client.admin.command("ping")
    print("✅ Successfully connected to MongoDB Atlas!")
except Exception as e:
    print("❌ MongoDB Connection Error:", e)

# Select database and collection
db = client[os.getenv("MONGO_DB", "prospects_db")]
prospects_collection = db["prospects"]

# -------------------------------
# DB Utility Functions
# -------------------------------

def init_db():
    """Create indexes for faster lookups (like SQL CREATE INDEX)."""
    prospects_collection.create_index(
        [("platform", 1), ("platform_profile_id", 1)],
        unique=True
    )

def store_prospect(prospect: dict) -> dict:
    """Insert a new prospect document."""
    result = prospects_collection.insert_one(prospect)
    return {"status": "ok", "id": str(result.inserted_id)}

def get_prospect(platform: str, profile_id: str) -> dict:
    """Fetch a prospect by platform + profile_id."""
    return prospects_collection.find_one(
        {"platform": platform, "platform_profile_id": profile_id},
        {"_id": 0}  # exclude MongoDB's _id field from result
    )

def update_prospect(platform: str, profile_id: str, updates: dict) -> dict:
    """Update an existing prospect document."""
    result = prospects_collection.update_one(
        {"platform": platform, "platform_profile_id": profile_id},
        {"$set": updates}
    )
    return {"status": "ok", "matched": result.matched_count, "modified": result.modified_count}

def list_prospects(limit: int = 10) -> list:
    """Return a list of prospects (default limit=10)."""
    cursor = prospects_collection.find({}, {"_id": 0}).limit(limit)
    return list(cursor)

def delete_prospect(platform: str, profile_id: str) -> dict:
    """Delete a prospect by platform + profile_id."""
    result = prospects_collection.delete_one(
        {"platform": platform, "platform_profile_id": profile_id}
    )
    return {"status": "ok", "deleted": result.deleted_count}

# -------------------------------
# Example usage
# -------------------------------
# if __name__ == "__main__":
#     init_db()

#     # Create a sample prospect (using your Pydantic model)
#     sample = Prospect(
#         platform="Instagram",
#         platform_profile_id="12345",
#         handle="myhandle",
#         display_name="Test User",
#         bio="Just testing MongoDB Atlas 🚀",
#         followers_count=1000,
#         hashtags=["#mongo", "#atlas"],
#         posts=[]
#     )

#     # Store in MongoDB
#     inserted = store_prospect(sample.dict())
#     print("Inserted:", inserted)

#     # Fetch back
#     fetched = get_prospect("Instagram", "12345")
#     print("Fetched:", fetched)
