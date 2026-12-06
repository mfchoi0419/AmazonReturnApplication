import os 
import mysql.connector
import traceback

from pathlib import Path
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

class Database:
    def __init__(self):
        self.mysql_conn = None
        self.mongo_client = None
        self.mongo_db = None

    def connect_mysql(self):
        self.mysql_conn = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "127.0.0.1"),
            port=int(os.getenv("MYSQL_PORT", "3306")),
            user=os.getenv("MYSQL_USER"),
            password=os.getenv("MYSQL_PASSWORD"),
            database=os.getenv("MYSQL_DATABASE")
        )

        print("Successfully connected to MySQL!")
        return self.mysql_conn

    def connect_mongodb(self):
        self.mongo_client = MongoClient(
            os.getenv("MONGO_URI", "mongodb://localhost:27017/"),
            serverSelectionTimeoutMS=5000
        )

        self.mongo_client.admin.command("ping")

        self.mongo_db = self.mongo_client.get_database(
            os.getenv("MONGO_DATABASE", "AmazonReturnService")
        )

        print("Successfully connected to MongoDB!")
        return self.mongo_db

    def disconnect(self):
        if self.mysql_conn is not None:
            if self.mysql_conn.is_connected():
                self.mysql_conn.close()
                print("MySQL connection closed.")

        if self.mongo_client is not None:
            self.mongo_client.close()
            print("MongoDB connection closed.")

if __name__ == "__main__":
    database = Database()

    try:
        mysql_conn = database.connect_mysql()
        mongo_db = database.connect_mongodb()

        cursor = mysql_conn.cursor()

        try:
            cursor.execute("SHOW TABLES")

            print("\nAvailable MySQL tables:")
            for table in cursor.fetchall():
                print(f"  - {table[0]}")

            cursor.execute("SELECT COUNT(*) FROM CUSTOMER")
            customer_count = cursor.fetchone()[0]

            print(f"\nMySQL customer count: {customer_count}")

        finally:
            cursor.close()

        print(f"\nMongoDB database: {mongo_db.name}")
        print(f"Existing collections: {mongo_db.list_collection_names()}")

        print("\nAll database connection tests passed!")

    except Exception as error:
        traceback.print_exc()
        raise SystemExit(1)
    
    finally:
        database.disconnect()