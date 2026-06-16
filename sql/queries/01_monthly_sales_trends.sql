-- Monthly Sales Trends
-- Executive Summary / Product Analysis Pages
SELECT
    d.Year,
    d.Month,
    d.MonthName,
    d.QuarterName,
    COUNT(DISTINCT s.OrderID)                        AS TotalOrders,
    SUM(s.Quantity)                                  AS TotalUnitsSold,
    SUM(s.TotalAmount)                               AS TotalRevenue,
    SUM(s.ProfitAmount)                              AS TotalProfit,
    AVG(s.TotalAmount)                               AS AvgOrderValue,
    SUM(s.TotalAmount) / NULLIF(SUM(s.Quantity), 0)  AS AvgUnitPrice,
    SUM(s.ProfitAmount) / NULLIF(SUM(s.TotalAmount), 0) * 100 AS ProfitMarginPct
FROM Fact_Sales s
JOIN Dim_Date d ON s.OrderDateKey = d.DateKey
GROUP BY d.Year, d.Month, d.MonthName, d.QuarterName
ORDER BY d.Year, d.Month
;