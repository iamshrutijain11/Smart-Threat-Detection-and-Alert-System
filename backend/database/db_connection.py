from pymongo import MongoClient
from dotenv import load_dotenv
import os
import certifi

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME")


if MONGO_URI and MONGO_URI.startswith("mongodb+srv://"):
    direct_uri = MONGO_URI.replace(
        "mongodb+srv://",
        "mongodb://"
    ).replace(
        "ignite-database.evjyqds.mongodb.net",
        "ac-h1melxa-shard-00-00.evjyqds.mongodb.net:27017,ac-h1melxa-shard-00-01.evjyqds.mongodb.net:27017,ac-h1melxa-shard-00-02.evjyqds.mongodb.net:27017"
    )
    
    if "ssl=true" not in direct_uri.lower():
        separator = "&" if "?" in direct_uri else "?"
        direct_uri += f"{separator}ssl=true"
    
    print(f"Using direct connection (non-SRV)")
    MONGO_URI = direct_uri

try:
    client = MongoClient(
        MONGO_URI,
        tls=True,
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=30000,
        tlsAllowInvalidCertificates=False,
        directConnection=False, 
    )
    
    db = client[DB_NAME]

    def ping_db():
        try:
            client.admin.command("ping")
            print("✅ MongoDB connected successfully!")
            return True
        except Exception as e:
            print("❌ MongoDB connection failed:", e)
            return False

    if __name__ == "__main__":
        ping_db()

except Exception as e:
    print(f"❌ Failed to create MongoDB client: {e}")
    print("\n⚠️  This error is likely due to outdated OpenSSL in your Python installation.")
    print("Recommended fix: Upgrade to Python 3.11 or newer")