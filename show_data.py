from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")

db = client["your_database_name"]
collection = db["your_collection_name"]

for doc in collection.find():
    print(doc)