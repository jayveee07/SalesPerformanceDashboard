-- Executive Summary KPIs
SELECT
    SUM(s.TotalAmount)                                           AS TotalRevenue,
    SUM(s.ProfitAmount)                                          AS TotalProfit,
    SUM(s.ProfitAmount) / NULLIF(SUM(s.TotalAmount), 0) * 100    AS ProfitMarginPct,
    COUNT(DISTINCT s.OrderID)                                    AS TotalOrders,
    COUNT(DISTINCT s.CustomerID)                                 AS TotalCustomers,
    SUM(s.Quantity)                                              AS TotalUnitsSold,
    AVG(s.TotalAmount)                                           AS AvgOrderValue,
    COUNT(DISTINCT s.CustomerID) * 1.0 / NULLIF(COUNT(DISTINCT s.OrderID), 0) AS OrdersPerCustomer
FROM Fact_Sales s
WHERE s.OrderDateKey >= CONVERT(INT, FORMAT(DATEADD(YEAR, -1, GETDATE()), 'yyyyMMdd'))
;