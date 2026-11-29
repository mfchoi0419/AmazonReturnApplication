import os
import mysql.connector
import pandas as pd

from dotenv import load_dotenv

load_dotenv()

class Database:

    def __init__(
            self,
            host=None,
            port=None,
            user=None,
            password=None,
            database=None
    ):
        self.host = (
            host if host is not None
            else os.getenv("DB_HOST", "127.0.0.1")
        )

        self.port = int(
            port if port is not None
            else os.getenv("DB_PORT", "3306")
        )

        self.user = (
            user if user is not None 
            else os.getenv("DB_USER", "root")
        )

        self.password = (
            password if password is not None
            else os.getenv("DB_PASSWORD", "")
        )

        self.database = (
            database if database is not None
            else os.getenv("DB_NAME", "AmazonReturnService")
        )

        self.connection = None 

    def connect(self):

        self.connection = mysql.connector.connect(
            host=self.host,
            port=self.port,
            user=self.user,
            password=self.password,
            database=self.database,
            connection_timeout=5
        )

    def disconnect(self):

        if self.connection and self.connection.is_connected():
            self.connection.close()

    def execute_query(self, query):

        if not self.connection or not self.connection.is_connected():
            self.connect()

        cursor = self.connection.cursor(dictionary=True)

        try:
            cursor.execute(query)

            records = cursor.fetchall()

            return pd.DataFrame(
                records,
                columns=cursor.column_names 
            )

        finally:
            cursor.close()