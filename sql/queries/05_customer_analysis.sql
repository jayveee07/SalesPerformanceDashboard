-- Customer Analysis
-- Customer Analysis Page
SELECT
    c.CustomerID,
    c.FirstName + ' ' + c.LastName AS CustomerName,
    c.City,
    c.State,
    c.CustomerSegment,
    COUNT(DISTINCT s.OrderID)    AS TotalOrders,
    SUM(s.TotalAmount)           AS TotalSpent,
    SUM(s.ProfitAmount)          AS TotalProfitGenerated,
    AVG(s.TotalAmount)           AS AvgOrderValue,
    SUM(s.Quantity)              AS TotalUnitsPurchased,
    DATEDIFF(DAY, MAX(s.OrderDateKey), CONVERT(INT, FORMAT(GETDATE(), 'yyyyMMdd'))) AS DaysSinceLastOrder,
    COUNT(DISTINCT p.Category)   AS CategoriesPurchased,
    CASE
        WHEN COUNT(DISTINCT s.OrderID) >= 10 THEN 'VIP'
        WHEN COUNT(DISTINCT s.OrderID) >= 5  THEN 'Loyal'
        WHEN COUNT(DISTINCT s.OrderID) >= 2  THEN 'Regular'
        ELSE 'New'
    END AS CustomerTier,
    ROW_NUMBER() OVER (ORDER BY SUM(s.TotalAmount) DESC) AS RevenueRank
FROM Fact_Sales s
JOIN Dim_Customer c ON s.CustomerID = c.CustomerID
JOIN Dim_Product p ON s.ProductID = p.ProductID
GROUP BY c.CustomerID, c.FirstName, c.LastName, c.City, c.State, c.CustomerSegment
ORDER BY TotalSpent DESC
;