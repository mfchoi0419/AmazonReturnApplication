// Retrieve 5 customer documents
db.customers.find().limit(5);

// Retrieve products priced between $200 and $300
db.products.find(
    {
        Price: { $gte: 200, $lte: 300 }
    },
    {
        _id: 0,
        ProductID: 1,
        ProductName: 1,
        Price: 1
    }
).sort({ Price: -1 });

// Retrieve return reason distribution using your embedded return items.
db.return_orders.aggregate([
    {
        $unwind: "$Items"
    },
    {
        $group : {
            _id: "$Items.ReturnReason",
            ItemCount: { $sum: 1 },
            TotalQty: { $sum: "$Items.Quantity" }
        }
    },
    {
        $sort: { ItemCount: -1 }
    }
]);