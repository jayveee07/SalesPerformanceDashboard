-- ============================================================
-- Sales Performance Dashboard - PostgreSQL Views
-- ============================================================

CREATE OR REPLACE VIEW vw_MonthlySales AS
SELECT
    d.Year,
    d.Month,
    d.MonthName,
    d.QuarterName,
    COUNT(DISTINCT s.OrderID)    AS TotalOrders,
    SUM(s.Quantity)              AS TotalUnitsSold,
    SUM(s.TotalAmount)           AS TotalRevenue,
    SUM(s.ProfitAmount)          AS TotalProfit,
    AVG(s.TotalAmount)           AS AvgOrderValue,
    SUM(s.TotalAmount) / NULLIF(SUM(s.Quantity), 0) AS AvgUnitPrice,
    SUM(s.ProfitAmount) / NULLIF(SUM(s.TotalAmount), 0) * 100 AS ProfitMarginPct
FROM Fact_Sales s
JOIN Dim_Date d ON s.OrderDateKey = d.DateKey
GROUP BY d.Year, d.Month, d.MonthName, d.QuarterName;

CREATE OR REPLACE VIEW vw_TopProducts AS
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
GROUP BY p.ProductID, p.ProductName, p.Category, p.SubCategory, p.Brand;

CREATE OR REPLACE VIEW vw_RegionalPerformance AS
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
    COUNT(DISTINCT s.CustomerID) AS UniqueCustomers
FROM Fact_Sales s
JOIN Dim_Store st ON s.StoreID = st.StoreID
GROUP BY st.Region, st.State, st.City, st.StoreName;
