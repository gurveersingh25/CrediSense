
from pymongo import MongoClient

# Connect Python to the local MongoDB server
client = MongoClient("mongodb://localhost:27017/")

# Select the project database and collection
db = client["mudra_loan_ca2"]
collection = db["loan_records"]

try:
    # CREATE: insert a temporary demonstration record
    demo = {
        "record_type": "crud_demo",
        "business": "Demo Business",
        "default": 0
    }

    result = collection.insert_one(demo)
    demo_id = result.inserted_id
    print("CREATE: document inserted")

    # READ: retrieve that record using its unique ID
    found = collection.find_one({"_id": demo_id})
    print("READ:", found)

    # UPDATE: change the business name
    result = collection.update_one(
        {"_id": demo_id},
        {"$set": {"business": "Updated Demo Business"}}
    )
    print("UPDATE: modified =", result.modified_count)

    # READ again to verify the change
    print("UPDATED:", collection.find_one({"_id": demo_id}))

    # DELETE: remove only the temporary record
    result = collection.delete_one({"_id": demo_id})
    print("DELETE: deleted =", result.deleted_count)

    # Verify that all original loan records remain
    print("Loan records remaining:", collection.count_documents({}))

finally:
    client.close()
