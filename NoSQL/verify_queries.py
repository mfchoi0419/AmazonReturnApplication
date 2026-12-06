from datetime import datetime, date, timedelta
from decimal import Decimal
from pprint import pprint

from database import Database

class QueryVerifier:
    def __init__(self):
        self.database = Database()
        self.mysql_conn = None
        self.mongo_db = None
        self.passed = 0
        self.failed = 0

    def connect(self):
        self.mysql_conn = self.database.connect_mysql()
        self.mongo_db = self.database.connect_mongodb()

    def mysql_query(self, query):
        cursor = self.mysql_conn.cursor(dictionary=True)

        try:
            cursor.execute(query)
            return cursor.fetchall()
        finally:
            cursor.close()

    def mongo_query(self, collection, pipeline):
        return list(
            self.mongo_db[collection].aggregate(pipeline)
        )

    def normalize(self, value):
        if isinstance(value, datetime):
            return value.date().isoformat()

        if isinstance(value, date):
            return value.isoformat()

        if isinstance(value, timedelta):
            return str(value)

        if isinstance(value, Decimal):
            return int(value) if value == int(value) else str(value)

        if isinstance(value, dict):
            return {
                key: self.normalize(val)
                for key, val in value.items()
            }

        if isinstance(value, list):
            return [self.normalize(item) for item in value]

        return value

    def compare(self, name, mysql_results, mongo_results):
        expected = self.normalize(mysql_results)
        actual = self.normalize(mongo_results)

        expected = sorted(expected, key=lambda x: repr(sorted(x.items())))
        actual = sorted(actual, key=lambda x: repr(sorted(x.items())))

        print(f"\n=== {name} ===")
        print(f"MySQL records:   {len(expected)}")
        print(f"MongoDB records: {len(actual)}")

        if expected == actual:
            self.passed += 1
            print("[PASS] Query results match")
        else:
            self.failed += 1
            print("[FAIL] Query results do not match")

            print("\nMySQL results:")
            pprint(expected)

            print("\nMongoDB results:")
            pprint(actual)

    # Query 1: Driver Pickup Schedule
    def query1(self):
        mysql_results = self.mysql_query("""
            SELECT
                ro.ReturnID,
                d.DriverName,
                c.CustomerName,
                c.Street,
                c.City,
                c.State,
                c.ZIP,
                ro.DropOffDate,
                ro.DropOffTime,
                ro.HandoffPreference,
                ri.ReturnItemID,
                ri.ProductID,
                ri.ReturnReason,
                ri.Quantity,
                ri.SupplierReturnDate
            FROM RETURN_ORDER ro
            JOIN DRIVER d
                ON ro.DriverID = d.DriverID
            JOIN CUSTOMER c
                ON ro.CustomerID = c.CustomerID
            JOIN RETURN_ITEM ri
                ON ro.ReturnID = ri.ReturnID
            WHERE ro.DriverID = 100024
                AND ro.DropOffDate = '2026-01-11'
        """)

        mongo_results = self.mongo_query("return_orders", [
            {
                "$match": {
                    "DriverID": 100024,
                    "DropOffDate": datetime(2026, 1, 11)
                }
            },
            {
                "$lookup": {
                    "from": "drivers",
                    "localField": "DriverID",
                    "foreignField": "_id",
                    "as": "Driver"
                }
            },
            {
                "$lookup": {
                    "from": "customers",
                    "localField": "CustomerID",
                    "foreignField": "_id",
                    "as": "Customer"
                }
            },
            {"$unwind": "$Driver"},
            {"$unwind": "$Customer"},
            {"$unwind": "$Items"},
            {
                "$project": {
                    "_id": 0,
                    "ReturnID": "$_id",
                    "DriverName": "$Driver.DriverName",
                    "CustomerName": "$Customer.CustomerName",
                    "Street": "$Customer.Address.Street",
                    "City": "$Customer.Address.City",
                    "State": "$Customer.Address.State",
                    "ZIP": "$Customer.Address.ZIP",
                    "DropOffDate": 1,
                    "DropOffTime": 1,
                    "HandoffPreference": 1,
                    "ReturnItemID": "$Items.ReturnItemID",
                    "ProductID": "$Items.ProductID",
                    "ReturnReason": "$Items.ReturnReason",
                    "Quantity": "$Items.Quantity",
                    "SupplierReturnDate": "$Items.SupplierReturnDate"
                }
            }
        ])

        self.compare(
            "Q1 - Driver Pickup Schedule",
            mysql_results,
            mongo_results
        )

    # Query 2: Return Reason Analysis
    def query2(self):
        mysql_results = self.mysql_query("""
            SELECT
                ReturnReason,
                COUNT(*) AS ItemCount,
                SUM(Quantity) AS TotalQuantity
            FROM RETURN_ITEM
            GROUP BY ReturnReason
        """)

        mongo_results = self.mongo_query("return_orders", [
            {"$unwind": "$Items"},
            {
                "$group": {
                    "_id": "$Items.ReturnReason",
                    "ItemCount": {"$sum": 1},
                    "TotalQuantity": {
                        "$sum": "$Items.Quantity"
                    }
                }
            },
            {
                "$project": {
                    "_id": 0,
                    "ReturnReason": "$_id",
                    "ItemCount": 1,
                    "TotalQuantity": 1
                }
            }
        ])

        self.compare(
            "Q2 - Return Reason Analysis",
            mysql_results,
            mongo_results
        )

    # Query 3: Supplier Return Schedule
    def query3(self):
        mysql_results = self.mysql_query("""
            SELECT
                ri.ReturnID,
                ri.ReturnItemID,
                p.ProductID,
                p.ProductName,
                s.SupplierName,
                ri.Quantity,
                ri.SupplierReturnDate
            FROM RETURN_ITEM ri
            JOIN PRODUCT p
                ON ri.ProductID = p.ProductID
            JOIN SUPPLIER s
                ON p.SupplierID = s.SupplierID
            WHERE ri.ReturnReason = 'Repairable'
                AND ri.SupplierReturnDate IS NOT NULL
            ORDER BY
                ri.SupplierReturnDate,
                ri.ReturnID,
                ri.ReturnItemID
            LIMIT 10
        """)

        mongo_results = self.mongo_query("return_orders", [
            {"$unwind": "$Items"},
            {
                "$match": {
                    "Items.ReturnReason": "Repairable",
                    "Items.SupplierReturnDate": {"$ne": None}
                }
            },
            {
                "$lookup": {
                    "from": "products",
                    "localField": "Items.ProductID",
                    "foreignField": "_id",
                    "as": "Product"
                }
            },
            {"$unwind": "$Product"},
            {
                "$project": {
                    "_id": 0,
                    "ReturnID": "$_id",
                    "ReturnItemID": "$Items.ReturnItemID",
                    "ProductID": "$Items.ProductID",
                    "ProductName": "$Product.ProductName",
                    "SupplierName": "$Product.Supplier.SupplierName",
                    "Quantity": "$Items.Quantity",
                    "SupplierReturnDate": "$Items.SupplierReturnDate"
                }
            },
            {
                "$sort": {
                    "SupplierReturnDate": 1,
                    "ReturnID": 1,
                    "ReturnItemID": 1
                }
            },
            {"$limit": 10}
        ])

        self.compare(
            "Q3 - Supplier Return Schedule",
            mysql_results,
            mongo_results
        )

    # Query 4: Warehouse Intake Analysis
    def query4(self):
        mysql_results = self.mysql_query("""
            SELECT
                w.WarehouseID,
                w.WarehouseAddress,
                ri.ReturnReason,
                COUNT(*) AS ItemCount,
                SUM(ri.Quantity) AS TotalQuantity
            FROM RETURN_ORDER ro
            JOIN RETURN_ITEM ri
                ON ro.ReturnID = ri.ReturnID
            JOIN WAREHOUSE w
                ON ro.WarehouseID = w.WarehouseID
            GROUP BY
                w.WarehouseID,
                w.WarehouseAddress,
                ri.ReturnReason
        """)

        mongo_results = self.mongo_query("return_orders", [
            {"$unwind": "$Items"},
            {
                "$group": {
                    "_id": {
                        "WarehouseID": "$WarehouseID",
                        "ReturnReason": "$Items.ReturnReason"
                    },
                    "ItemCount": {"$sum": 1},
                    "TotalQuantity": {
                        "$sum": "$Items.Quantity"
                    }
                }
            },
            {
                "$lookup": {
                    "from": "warehouses",
                    "localField": "_id.WarehouseID",
                    "foreignField": "_id",
                    "as": "Warehouse"
                }
            },
            {"$unwind": "$Warehouse"},
            {
                "$project": {
                    "_id": 0,
                    "WarehouseID": "$_id.WarehouseID",
                    "WarehouseAddress": "$Warehouse.WarehouseAddress",
                    "ReturnReason": "$_id.ReturnReason",
                    "ItemCount": 1,
                    "TotalQuantity": 1
                }
            }
        ])

        self.compare(
            "Q4 - Warehouse Intake Analysis",
            mysql_results,
            mongo_results
        )

    def run(self):
        try:
            self.connect()

            self.query1()
            self.query2()
            self.query3()
            self.query4()

            print("\n=== Query Verification Summary ===")
            print(f"Passed:  {self.passed}")
            print(f"Failed:  {self.failed}")
            print(f"Total:   {self.passed + self.failed}")

            if self.failed == 0:
                print("\nAll query verification tests passed!")
            else:
                print("\nQuery verification failed.")
                raise SystemExit(1)

        finally:
            self.database.disconnect()

if __name__ == "__main__":
    verifier = QueryVerifier()
    verifier.run()