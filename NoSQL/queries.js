db.return_orders.aggregate([
    {
        $match: {
            DriverID: 100024,
            DropOffDate: ISODate("2026-01-11T00:00:00Z")
        }
    },
    {
        $lookup: {
            from: "drivers",
            localField: "DriverID",
            foreignField: "_id",
            as: "Driver"
        }
    },
    {
        $lookup: {
            from: "customers",
            localField: "CustomerID",
            foreignField: "_id",
            as: "Customer"
        }
    },
    {
        $unwind: "$Driver"
    },
    {
        $unwind: "$Customer"
    },
    {
        $project: {
            ReturnID: "$_id",
            DriverName: "$Driver.DriverName",
            CustomerName: "$Customer.CustomerName",
            Address: "$Customer.Address",
            DropOffDate: 1,
            DropOffTime: 1,
            HandoffPreference: 1,
            Items: 1
        }
    },
    {
        $sort: {
            DropOffTime: 1
        }
    }
]).toArray()

db.return_orders.aggregate([
    {
        $unwind: "$Items"
    },
    {
        $group: {
            _id: "$Items.ReturnReason",
            ItemCount: { $sum: 1 },
            TotalQuantity: { $sum: "$Items.Quantity" }
        }
    },
    {
        $project: {
            _id: 0,
            ReturnReasons: "$_id",
            ItemCount: 1,
            TotalQuantity: 1
        }
    },
    {
        $sort: {
            TotalQuantity: -1
        }
    }
]).toArray()

db.return_orders.aggregate([
    {
        $unwind: "$Items"
    },
    {
        $match: {
            "Items.ReturnReason": "Repairable",
            "Items.SupplierReturnDate": { $ne: null }
        }
    },
    {
        $lookup: {
            from: "products",
            localField: "Items.ProductID",
            foreignField: "_id",
            as: "Product"
        }
    },
    {
        $unwind: "$Product"
    },
    {
        $project: {
            _id: 0,
            ReturnID: "$_id",
            ReturnItemID: "$Items.ReturnItemID",
            ProductID: "$Items.ProductID",
            ProductName: "$Product.ProductName",
            SupplierName: "$Product.Supplier.SupplierName",
            Quantity: "$Items.Quantity",
            SupplierReturnDate: "$Items.SupplierReturnDate"
        }
    },
    {
        $sort: {
            SupplierReturnDate: 1,
            ReturnID: 1,
            ReturnItemID: 1
        }
    },
    {
        $limit: 10
    }
]).toArray()

db.return_orders.aggregate([
    {
        $unwind: "$Items"
    },
    {
        $group: {
            _id: {
                WarehouseID: "$WarehouseID",
                ReturnReason: "$Items.ReturnReason"
            },
            ItemCount: { $sum: 1 },
            TotalQuantity: { $sum: "$Items.Quantity" }
        }
    },
    {
        $lookup: {
            from: "warehouses",
            localField: "_id.WarehouseID",
            foreignField: "_id",
            as: "Warehouse"
        }
    },
    {
        $project: {
            _id: 0,
            WarehouseID: "$_id.WarehouseID",
            WarehouseAddress: "$Warehouse.WarehouseAddress",
            ReturnReasons: "$_id.ReturnReason",
            ItemCount: 1,
            TotalQuantity: 1
        }
    },
    {
        $sort: {
            WarehouseID: 1,
            TotalQuantity: -1
        }
    }
]).toArray()