class Queries:

    RETURN_REASONS = """
        SELECT ReturnReason,
               COUNT(*) AS ItemCount,
               SUM(Quantity) AS TotalQty
        FROM RETURN_ITEM
        GROUP BY ReturnReason
        ORDER BY ItemCount DESC;
    """

    WAREHOUSE_INTAKE = """
        SELECT o.WarehouseID,
               i.ReturnReason,
               COUNT(*) AS ItemCount
        FROM RETURN_ORDER o
        JOIN RETURN_ITEM i ON i.ReturnID = o.ReturnID
        GROUP BY o.WarehouseID, i.ReturnReason
        ORDER BY o.WarehouseID, i.ReturnReason
    """

    TOP_CUSTOMERS = """
        SELECT c.CustomerID,
               c.CustomerName,
               COUNT(o.ReturnID) as OrderCount
        FROM CUSTOMER c
        JOIN RETURN_ORDER o
            ON o.CustomerID = c.CustomerID
        GROUP BY c.CustomerID, c.CustomerName
        ORDER BY OrderCount DESC, c.CustomerID
        LIMIT 10;
    """