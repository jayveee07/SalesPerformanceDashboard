-- Revenue by Category
-- Product Analysis Page
SELECT
    p.Category,
    p.SubCategory,
    SUM(s.TotalAmount)    AS Revenue,
    SUM(s.ProfitAmount)   AS Profit,
    SUM(s.Quantity)       AS UnitsSold,
    COUNT(DISTINCT s.OrderID) AS OrderCount,
    COUNT(DISTINCT p.ProductID) AS ProductCount,
    SUM(s.TotalAmount) / NULLIF(COUNT(DISTINCT s.OrderID), 0) AS RevenuePerOrder,
    SUM(s.ProfitAmount) / NULLIF(SUM(s.TotalAmount), 0) * 100 AS ProfitMarginPct,
    SUM(s.TotalAmount) * 100.0 / SUM(SUM(s.TotalAmount)) OVER () AS RevenueSharePct
FROM Fact_Sales s
JOIN Dim_Product p ON s.ProductID = p.ProductID
GROUP BY p.Category, p.SubCategory
ORDER BY Revenue DESC
;