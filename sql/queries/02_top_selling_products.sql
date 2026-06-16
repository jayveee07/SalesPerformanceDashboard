-- Top-Selling Products
-- Product Analysis Page
SELECT TOP 20
    p.ProductID,
    p.ProductName,
    p.Category,
    p.SubCategory,
    p.Brand,
    SUM(s.Quantity)       AS TotalUnitsSold,
    SUM(s.TotalAmount)    AS TotalRevenue,
    SUM(s.ProfitAmount)   AS TotalProfit,
    SUM(s.TotalAmount) / NULLIF(SUM(s.Quantity), 0) AS AvgSellingPrice,
    RANK() OVER (ORDER BY SUM(s.TotalAmount) DESC)  AS RevenueRank
FROM Fact_Sales s
JOIN Dim_Product p ON s.ProductID = p.ProductID
WHERE s.OrderDateKey >= CONVERT(INT, FORMAT(DATEADD(YEAR, -1, GETDATE()), 'yyyyMMdd'))
GROUP BY p.ProductID, p.ProductName, p.Category, p.SubCategory, p.Brand
ORDER BY TotalRevenue DESC
;