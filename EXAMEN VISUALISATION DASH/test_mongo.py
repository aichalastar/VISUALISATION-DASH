from pymongo import MongoClient
import pandas as pd

client = MongoClient("mongodb://localhost:27017/")

db = client["bank_project"]
collection = db["banks"]

data = list(collection.find({}, {"_id":0}))

df = pd.DataFrame(data)

print("Shape :", df.shape)
print(df.head())