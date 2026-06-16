-- ============================================================
-- Sales Performance Dashboard - PostgreSQL Analysis Queries
-- ============================================================

-- -------------------------------------------------------
-- 01. MONTHLY SALES TRENDS
-- -------------------------------------------------------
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
ORDER BY d.Year, d.Month;

-- -------------------------------------------------------
-- 02. TOP-SELLING PRODUCTS
-- -------------------------------------------------------
SELECT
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
WHERE s.OrderDateKey >= CAST(TO_CHAR(NOW() - INTERVAL '1 year', 'YYYYMMDD') AS INTEGER)
GROUP BY p.ProductID, p.ProductName, p.Category, p.SubCategory, p.Brand
ORDER BY TotalRevenue DESC
LIMIT 20;

-- -------------------------------------------------------
-- 03. REVENUE BY CATEGORY
-- -------------------------------------------------------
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
ORDER BY Revenue DESC;

-- -------------------------------------------------------
-- 04. REGIONAL PERFORMANCE
-- -------------------------------------------------------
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
WHERE s.OrderDateKey >= CAST(TO_CHAR(NOW() - INTERVAL '1 year', 'YYYYMMDD') AS INTEGER)
GROUP BY st.Region, st.State, st.City, st.StoreName
ORDER BY st.Region, TotalRevenue DESC;

-- -------------------------------------------------------
-- 05. CUSTOMER ANALYSIS
-- -------------------------------------------------------
SELECT
    c.CustomerID,
    c.FirstName || ' ' || c.LastName AS CustomerName,
    c.City,
    c.State,
    c.CustomerSegment,
    COUNT(DISTINCT s.OrderID)    AS TotalOrders,
    SUM(s.TotalAmount)           AS TotalSpent,
    SUM(s.ProfitAmount)          AS TotalProfitGenerated,
    AVG(s.TotalAmount)           AS AvgOrderValue,
    SUM(s.Quantity)              AS TotalUnitsPurchased,
    EXTRACT(DAY FROM NOW() - MAX(TO_DATE(s.OrderDateKey::TEXT, 'YYYYMMDD')))::INTEGER AS DaysSinceLastOrder,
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
ORDER BY TotalSpent DESC;

-- -------------------------------------------------------
-- 06. KPI SUMMARY
-- -------------------------------------------------------
SELECT
    SUM(s.TotalAmount)                                           AS TotalRevenue,
    SUM(s.ProfitAmount)                                          AS TotalProfit,
    SUM(s.ProfitAmount) / NULLIF(SUM(s.TotalAmount), 0) * 100    AS ProfitMarginPct,
    COUNT(DISTINCT s.OrderID)                                    AS TotalOrders,
    COUNT(DISTINCT s.CustomerID)                                 AS TotalCustomers,
    SUM(s.Quantity)                                              AS TotalUnitsSold,
    AVG(s.TotalAmount)                                           AS AvgOrderValue,
    COUNT(DISTINCT s.CustomerID)::NUMERIC / NULLIF(COUNT(DISTINCT s.OrderID), 0) AS OrdersPerCustomer
FROM Fact_Sales s
WHERE s.OrderDateKey >= CAST(TO_CHAR(NOW() - INTERVAL '1 year', 'YYYYMMDD') AS INTEGER);

-- -------------------------------------------------------
-- 07. DAILY SALES TREND (for Power BI line chart)
-- -------------------------------------------------------
SELECT
    d.FullDate,
    d.Year,
    d.MonthName,
    d.DayName,
    COUNT(DISTINCT s.OrderID)    AS Orders,
    SUM(s.Quantity)              AS UnitsSold,
    SUM(s.TotalAmount)           AS Revenue,
    SUM(s.ProfitAmount)          AS Profit
FROM Fact_Sales s
JOIN Dim_Date d ON s.OrderDateKey = d.DateKey
GROUP BY d.FullDate, d.Year, d.MonthName, d.DayName
ORDER BY d.FullDate;
