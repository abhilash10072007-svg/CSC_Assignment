"""Load initial CSC content into MongoDB. Run: python seed_db.py"""
from pymongo import MongoClient
from config import MONGODB_URI, MONGODB_DB
from data import COURSES, CENTERS

db = MongoClient(MONGODB_URI)[MONGODB_DB]
db.courses.delete_many({}); db.centers.delete_many({})
db.courses.insert_many(COURSES); db.centers.insert_many(CENTERS)
print(f"Seeded {len(COURSES)} courses and {len(CENTERS)} centres.")
