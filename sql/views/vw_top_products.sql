CREATE VIEW vw_TopProducts AS
SELECT
    p.ProductID,
    p.ProductName,
    p.Category,
    p.SubCategory,
    p.Brand,
    SUM(s.Quantity)       AS TotalUnitsSold,
    SUM(s.TotalAmount)    AS TotalRevenue,
    SUM(s.ProfitAmount)   AS TotalProfit,
    RANK() OVER (ORDER BY SUM(s.TotalAmount) DESC) AS RevenueRank
FROM Fact_Sales s
JOIN Dim_Product p ON s.ProductID = p.ProductID
GROUP BY p.ProductID, p.ProductName, p.Category, p.SubCategory, p.Brand
;