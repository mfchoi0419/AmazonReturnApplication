from database import Database

class Validator:
    def __init__(self):
        self.database = Database()
        self.mysql_conn = None
        self.mongo_db = None
        self.passed = 0
        self.failed = 0

    def connect(self):
        self.mysql_conn = self.database.connect_mysql()
        self.mongo_db = self.database.connect_mongodb()

    def fetch(self, query):
        cursor = self.mysql_conn.cursor()

        try:
            cursor.execute(query)
            return cursor.fetchall()

        finally:
            cursor.close()

    def scalar(self, query):
        return self.fetch(query)[0][0]

    def compare(self, name, expected, actual):
        if expected == actual:
            self.passed += 1
            status = "PASS"
        else:
            self.failed += 1
            status = "FAIL"

        print(f"[{status}] {name}")
        print(f"Expected: {expected}, Actual: {actual}")

    def validate_collections(self):
        print("\n=== Collection Counts ===")

        mapping = {
            "CUSTOMER": "customers",
            "PRODUCT": "products",
            "DRIVER": "drivers",
            "WAREHOUSE": "warehouses",
            "RETURN_ORDER": "return_orders"
        }

        for table, collection in mapping.items():
            expected = self.scalar(
                f"SELECT COUNT(*) FROM {table}"
            )

            actual = self.mongo_db[
                collection 
            ].count_documents({})

            self.compare(collection, expected, actual)

    def validate_embedded_documents(self):
        print("\n=== Embedded Documents ===")

        expected_items = self.scalar(
            "SELECT COUNT(*) FROM RETURN_ITEM"
        )

        actual_items = sum(
            len(order["Items"])
            for order in self.mongo_db.return_orders.find()
        )

        self.compare(
            "Embedded return items",
            expected_items,
            actual_items
        )

        expected_suppliers = self.scalar(
            "SELECT COUNT(DISTINCT SupplierID) FROM PRODUCT"
        )

        actual_suppliers = len(
            self.mongo_db.products.distinct(
                "Supplier.SupplierID"
            )
        )

        self.compare(
            "Distinct embedded suppliers",
            expected_suppliers,
            actual_suppliers
        )

        expected_trucks = self.scalar(
            "SELECT COUNT(DISTINCT LicensePlate) FROM DRIVER"
        )

        actual_trucks = len(
            self.mongo_db.drivers.distinct(
                "Truck.LicensePlate"
            )
        )

        self.compare(
            "Distinct embedded trucks",
            expected_trucks,
            actual_trucks
        )

    def validate_quantities(self):
        print("\n=== Return Quantities ===")

        expected = self.scalar(
            "SELECT SUM(Quantity) FROM RETURN_ITEM"
        )

        result = list(
            self.mongo_db.return_orders.aggregate([
                {"$unwind": "$Items"},
                {
                    "$group": {
                        "_id": None,
                        "TotalQuantity": {
                            "$sum": "$Items.Quantity"
                        }
                    }
                }
            ])
        )

        actual = result[0]["TotalQuantity"] if result else 0

        self.compare(
            "Total returned quantity",
            expected,
            actual 
        )

    def validate_return_reasons(self):
        print("\n=== Return Reason distribution ===")

        rows = self.fetch("""
            SELECT ReturnReason, COUNT(*), SUM(Quantity)
            FROM RETURN_ITEM
            GROUP BY ReturnReason
            """)

        expected = {
            reason: (count, int(quantity))
            for reason, count, quantity in rows 
        }

        results = self.mongo_db.return_orders.aggregate([
            {"$unwind": "$Items"},
            {
                "$group": {
                    "_id": "$Items.ReturnReason",
                    "ItemCount": {"$sum": 1},
                    "TotalQuantity": {
                        "$sum": "$Items.Quantity"
                    }
                }
            }
        ])

        actual = {
            row["_id"]: (
                row["ItemCount"],
                row["TotalQuantity"]
            )
            for row in results 
        }

        self.compare(
            "Return reason distribution",
            expected,
            actual 
        )

    def validate_references(self):
        print("\n=== Referential Integrity ===")

        customers = set(
            self.mongo_db.customers.distinct("_id")
        )

        drivers = set(
            self.mongo_db.drivers.distinct("_id")
        )

        warehouses = set(
            self.mongo_db.warehouses.distinct("_id")
        )

        products = set(
            self.mongo_db.products.distinct("_id")
        )

        invalid_customers = 0
        invalid_drivers = 0
        invalid_warehouses = 0
        invalid_products = 0

        for order in self.mongo_db.return_orders.find():

            if order["CustomerID"] not in customers:
                invalid_customers += 1

            if order["DriverID"] not in drivers:
                invalid_drivers += 1

            if order["WarehouseID"] not in warehouses:
                invalid_warehouses += 1

            for item in order["Items"]:
                if item["ProductID"] not in products:
                    invalid_products += 1

        self.compare(
            "Invalid customer references",
            0, invalid_customers 
        )

        self.compare(
            "Invalid driver references",
            0, invalid_drivers 
        )

        self.compare(
            "Invalid warehouse references",
            0, invalid_warehouses 
        )

        self.compare(
            "Invalid product references",
            0, invalid_products 
        )

    def run(self):
        try:
            self.connect()

            self.validate_collections()
            self.validate_embedded_documents()
            self.validate_quantities()
            self.validate_return_reasons()
            self.validate_references()

            print("\n=== Validation Summary ===")
            print(f"Passed: {self.passed}")
            print(f"Failed: {self.failed}")
            print(f"Total: {self.passed + self.failed}")

            if self.failed == 0:
                print("\nAll validation tests passed!")
            else:
                print("\nValidation failed.")
                raise SystemExit(1)
        finally:
            self.database.disconnect()

if __name__ == "__main__":
    validator = Validator()
    validator.run()