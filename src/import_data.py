
import json
from pathlib import Path

from pymongo import MongoClient

# 1. Locate the cleaned JSON dataset
project_dir = Path(__file__).resolve().parent.parent
json_file = project_dir / "data" / "mudra_loans_sample_1000.json"

# 2. Load JSON records
with json_file.open("r", encoding="utf-8") as file:
    records = json.load(file)

if not isinstance(records, list):
    raise ValueError("Expected a JSON array of loan records.")

print("JSON records loaded:", len(records))

# 3. Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["mudra_loan_ca2"]
collection = db["loan_records"]

try:
    # 4. Prevent duplicate imports
    existing_count = collection.count_documents({})

    if existing_count > 0:
        print("Collection already contains data.")
        print("Current document count:", existing_count)
        print("No records inserted; existing data preserved.")
    else:
        # 5. Insert records in batches of 200
        for start in range(0, len(records), 200):
            batch = records[start:start + 200]
            collection.insert_many(batch)

        print("Import completed successfully!")

    # 6. Verify the collection
    print("Total documents:", collection.count_documents({}))
    print("Default distribution:")

    pipeline = [
        {
            "$group": {
                "_id": "$default",
                "count": {"$sum": 1}
            }
        },
        {"$sort": {"_id": 1}}
    ]

    for result in collection.aggregate(pipeline):
        print(f"Default = {result['_id']}: {result['count']} records")

finally:
    client.close()
