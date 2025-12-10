from pymongo import MongoClient

MONGO_URI = "mongodb+srv://admin:Prince050803@cluster0.nhnrnl4.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"

connection=MongoClient(MONGO_URI)