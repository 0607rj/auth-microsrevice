from pymongo import MongoClient
import os

class MongoDBClient:
    _client = None

    @classmethod
    def get_client(self):
        if not self._client:
            uri = os.getenv(
                "MONGO_URI",
                "mongodb+srv://happyhome18110_db_user:DJBGxFljU5E1TWxX@cluster0.kjadtea.mongodb.net/"
            )
            self._client = MongoClient(uri, serverSelectionTimeoutMS=2000)
        return self._client
    
client = MongoDBClient.get_client()