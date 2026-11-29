class Analytics:

    @staticmethod
    def analyze_return_reasons(data):

        data = data.copy()

        total_items = data["ItemCount"].sum()
        total_quantity = data["TotalQty"].sum()

        data["Percentage"] = (
            data["ItemCount"] / total_items * 100
        ).round(2)

        most_common_reason = data.loc[
            data["ItemCount"].idxmax(),
            "ReturnReason"
        ]

        return {
            "data": data,
            "total_items": total_items,
            "total_quantity": total_quantity,
            "most_common_reason": most_common_reason 
        }

    @staticmethod
    def analyze_warehouse_intake(data):

        warehouse_totals = (
            data.groupby("WarehouseID")["ItemCount"]
            .sum()
            .reset_index()
        )

        busiest_warehouse = warehouse_totals.loc[
            warehouse_totals["ItemCount"].idxmax()
        ]

        average_intake = warehouse_totals[
            "ItemCount"
        ].mean()

        return {
            "data": warehouse_totals,
            "busiest_warehouse": busiest_warehouse["WarehouseID"],
            "maximum_intake": busiest_warehouse["ItemCount"],
            "average_intake": average_intake 
        }

    @staticmethod
    def analyze_top_customers(data):

        total_orders = data["OrderCount"].sum()
        average_orders = data["OrderCount"].mean()

        top_customer = data.loc[
            data["OrderCount"].idxmax()
        ]

        return {
            "data": data,
            "total_orders": total_orders,
            "average_orders": average_orders,
            "top_customer": top_customer["CustomerName"],
            "maximum_orders": top_customer["OrderCount"]
        }