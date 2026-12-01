import os
import certifi
from urllib.parse import quote_plus
from dotenv import load_dotenv
from pymongo import MongoClient


load_dotenv(override=True)


def get_collection():
    user = quote_plus(os.environ["MONGO_USER"])
    password = quote_plus(os.environ["MONGO_PASSWORD"])
    host = os.environ["MONGO_HOST"]
    uri = f"mongodb+srv://{user}:{password}@{host}/"
    client = MongoClient(uri, serverSelectionTimeoutMS=8000,tlsCAFile=certifi.where())
    return client["studybuddy"]["chunks"]