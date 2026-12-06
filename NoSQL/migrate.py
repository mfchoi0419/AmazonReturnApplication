from collections import defaultdict
from datetime import date, datetime, time, timedelta
from decimal import Decimal

from bson.decimal128 import Decimal128
from pymongo import ReplaceOne

from database import Database

class Migration:
    def __init__(self):
        self.database = Database()
        self.mysql_conn = None
        self.mongo_db = None

    def connect(self):
        self.mysql_conn = self.database.connect_mysql()
        self.mongo_db = self.database.connect_mongodb()

    # Extract MySQL records
    def fetch(self, query):
        cursor = self.mysql_conn.cursor(dictionary=True)

        try:
            cursor.execute(query)
            return cursor.fetchall()
        finally:
            cursor.close()

    #Convert MySQL data types to MongoDB-compatible types
    def convert(self, value):
        if isinstance(value, datetime):
            return value

        if isinstance(value, date):
            return datetime.combine(value, time.min)

        if isinstance(value, (time, timedelta)):
            return str(value)

        if isinstance(value, Decimal):
            return Decimal128(value)

        if isinstance(value, dict):
            return {
                key: self.convert(val)
                for key, val in value.items()
            }

        if isinstance(value, list):
            return [self.convert(item) for item in value]

        return value

    # Load documents into MongoDB
    def load(self, collection_name, documents):
        collection = self.mongo_db[collection_name]

        operations = [
            ReplaceOne(
                {"_id": document["_id"]},
                self.convert(document),
                upsert=True
            )
            for document in documents 
        ]

        if operations:
            collection.bulk_write(operations)

        print(
            f"{collection_name}: "
            f"{len(documents)} documents migrated"
        )

    # CUSTOMER -> customers
    def migrate_customers(self):
        rows = self.fetch("""
            SELECT CustomerID, CustomerName,
                   Street, City, State, ZIP
            FROM CUSTOMER        
        """)

        documents = []

        for row in rows:
            documents.append({
                "_id": row["CustomerID"],
                "CustomerName": row["CustomerName"],
                "Address": {
                    "Street": row["Street"],
                    "City": row["City"],
                    "State": row["State"],
                    "ZIP": row["ZIP"]
                }
            })

        self.load("customers", documents)

    # PRODUCT + SUPPLIER -> products
    def migrate_products(self):
        rows = self.fetch("""
            SELECT p.ProductID, p.ProductName,
                   p.Price, s.SupplierID,
                   s.SupplierName
            FROM PRODUCT p
            JOIN SUPPLIER s
                ON p.SupplierID = s.SupplierID
        """)

        documents = []

        for row in rows:
            documents.append({
                "_id": row["ProductID"],
                "ProductName": row["ProductName"],
                "Price": row["Price"],
                "Supplier": {
                    "SupplierID": row["SupplierID"],
                    "SupplierName": row["SupplierName"]
                }
            })

        self.load("products", documents)

    # DRIVER + RETURN_TRUCK -> drivers
    def migrate_drivers(self):
        rows = self.fetch("""
            SELECT d.DriverID, d.DriverName,
                   t.LicensePlate, t.VehicleModel
            FROM DRIVER d
            JOIN RETURN_TRUCK t
                ON d.LicensePlate = t.LicensePlate
        """)

        documents = []

        for row in rows:
            documents.append({
                "_id": row["DriverID"],
                "DriverName": row["DriverName"],
                "Truck": {
                    "LicensePlate": row["LicensePlate"],
                    "VehicleModel": row["VehicleModel"]
                }
            })

        self.load("drivers", documents)

    # WAREHOUSE -> warehouse
    def migrate_warehouses(self):
        rows = self.fetch("""
            SELECT WarehouseID, WarehouseAddress
            FROM WAREHOUSE
        """)

        documents = []

        for row in rows:
            documents.append({
                "_id": row["WarehouseID"],
                "WarehouseAddress": row["WarehouseAddress"]
            })

        self.load("warehouses", documents)

    #RETURN_ORDER + RETURN_ITEM -> return_orders
    def migrate_return_orders(self):
        orders = self.fetch("""
            SELECT *
            FROM RETURN_ORDER
        """)

        items = self.fetch("""
            SELECT *
            FROM RETURN_ITEM
            ORDER BY ReturnID, ReturnItemID
        """)

        grouped_items = defaultdict(list)

        for item in items:
            grouped_items[item["ReturnID"]].append({
                "ReturnItemID": item["ReturnItemID"],
                "ProductID": item["ProductID"],
                "Quantity": item["Quantity"],
                "ReturnReason": item["ReturnReason"],
                "SupplierReturnDate": item["SupplierReturnDate"]
            })

        documents = []

        for order in orders:
            documents.append({
                "_id": order["ReturnID"],
                "CustomerID": order["CustomerID"],
                "DriverID": order["DriverID"],
                "WarehouseID": order["WarehouseID"],
                "DropOffDate": order["DropOffDate"],
                "DropOffTime": order["DropOffTime"],
                "HandoffPreference": order["HandoffPreference"],
                "QRCodeValue": order["QRCodeValue"],
                "Items": grouped_items[order["ReturnID"]]
            })

        self.load("return_orders", documents)

    # Create MongoDB indexes
    def create_indexes(self):
        self.mongo_db.return_orders.create_index(
            [("DriverID", 1), ("DropOffDate", 1)]
        )

        self.mongo_db.return_orders.create_index(
            "CustomerID"
        )

        self.mongo_db.return_orders.create_index(
            "WarehouseID"
        )

        self.mongo_db.return_orders.create_index(
            "Items.ProductID"
        )

        self.mongo_db.return_orders.create_index(
            "QRCodeValue", unique=True
        )

        self.mongo_db.drivers.create_index(
            "Truck.LicensePlate", unique=True 
        )

        print("MongoDB indexes created successfully.")

    # Execute the complete migration
    def run(self):
        try:
            self.connect()

            print("\nStarting MySQL to MongoDB migration...\n")

            self.migrate_customers()
            self.migrate_products()
            self.migrate_drivers()
            self.migrate_warehouses()
            self.migrate_return_orders()

            self.create_indexes()

            print("\nMigration completed successfully!")

        finally:
            self.database.disconnect()

if __name__ == "__main__":
    migration = Migration()
    migration.run()
