-- Regional Performance
-- Regional Analysis Page
SELECT
    st.Region,
    st.State,
    st.City,
    st.StoreName,
    COUNT(DISTINCT s.OrderID)    AS TotalOrders,
    SUM(s.Quantity)              AS TotalUnitsSold,
    SUM(s.TotalAmount)           AS TotalRevenue,
    SUM(s.ProfitAmount)          AS TotalProfit,
    AVG(s.TotalAmount)           AS AvgOrderValue,
    SUM(s.ProfitAmount) / NULLIF(SUM(s.TotalAmount), 0) * 100 AS ProfitMarginPct,
    SUM(s.TotalAmount) * 100.0 / SUM(SUM(s.TotalAmount)) OVER (PARTITION BY st.Region) AS RegionSharePct,
    COUNT(DISTINCT s.CustomerID) AS UniqueCustomers
FROM Fact_Sales s
JOIN Dim_Store st ON s.StoreID = st.StoreID
WHERE s.OrderDateKey >= CONVERT(INT, FORMAT(DATEADD(YEAR, -1, GETDATE()), 'yyyyMMdd'))
GROUP BY st.Region, st.State, st.City, st.StoreName
ORDER BY st.Region, TotalRevenue DESC
;