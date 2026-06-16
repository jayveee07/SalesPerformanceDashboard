CREATE VIEW vw_RegionalPerformance AS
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
GROUP BY st.Region, st.State, st.City, st.StoreName
;