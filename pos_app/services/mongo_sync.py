from pymongo import MongoClient
import certifi

class MongoSync:
    """Handles synchronization with the MongoDB cloud database."""

    def __init__(self, connection_string, database_name):
        self.client = MongoClient(connection_string, tlsCAFile=certifi.where())
        self.db = self.client[database_name]
        self.products_collection = self.db.products
        self.transactions_collection = self.db.transactions

    def upload_transaction(self, transaction_data):
        """Uploads a completed transaction to the cloud."""
        try:
            self.transactions_collection.insert_one(transaction_data)
            print("Transaction successfully uploaded to MongoDB.")
            return True
        except Exception as e:
            print(f"Error uploading transaction: {e}")
            return False

    def download_products(self):
        """Downloads all products from the cloud."""
        try:
            products = list(self.products_collection.find({}))
            print("Products successfully downloaded from MongoDB.")
            return products
        except Exception as e:
            print(f"Error downloading products: {e}")
            return None

    def close(self):
        """Closes the MongoDB connection."""
        self.client.close()
        print("MongoDB connection closed.")