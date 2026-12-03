from pymongo import MongoClient

# Connect to the local MongoDB server
client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=5000)

try:
    # Verify that the server is reachable
    client.admin.command("ping")
    print("MongoDB connection successful!")

    # Select the project database and collection
    db = client["mudra_loan_ca2"]
    collection = db["loan_records"]

    print("Database:", db.name)
    print("Collection:", collection.name)

finally:
    client.close()