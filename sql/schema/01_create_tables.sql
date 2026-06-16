-- ============================================================
-- Sales Performance Dashboard - Database Schema
-- Database: SQL Server / Azure SQL Database
-- ============================================================

-- Dimension: Date
CREATE TABLE Dim_Date (
    DateKey         INT PRIMARY KEY,
    FullDate        DATE NOT NULL,
    Year            INT NOT NULL,
    Quarter         INT NOT NULL,
    QuarterName     CHAR(2) NOT NULL, -- Q1, Q2, Q3, Q4
    Month           INT NOT NULL,
    MonthName       VARCHAR(10) NOT NULL,
    MonthShortName  CHAR(3) NOT NULL,
    Day             INT NOT NULL,
    DayOfWeek       INT NOT NULL,
    DayName         VARCHAR(10) NOT NULL,
    IsWeekend       BIT NOT NULL DEFAULT 0,
    IsHoliday       BIT NOT NULL DEFAULT 0
);

-- Dimension: Product
CREATE TABLE Dim_Product (
    ProductID       INT IDENTITY(1,1) PRIMARY KEY,
    ProductName     VARCHAR(100) NOT NULL,
    Category        VARCHAR(50) NOT NULL,
    SubCategory     VARCHAR(50),
    Brand           VARCHAR(50),
    UnitPrice       DECIMAL(10,2) NOT NULL,
    CostPrice       DECIMAL(10,2),
    SupplierID      INT,
    CreatedDate     DATETIME DEFAULT GETDATE()
);

-- Dimension: Customer
CREATE TABLE Dim_Customer (
    CustomerID      INT IDENTITY(1,1) PRIMARY KEY,
    FirstName       VARCHAR(50) NOT NULL,
    LastName        VARCHAR(50) NOT NULL,
    Email           VARCHAR(100),
    Phone           VARCHAR(20),
    Gender          CHAR(1),
    DateOfBirth     DATE,
    Address         VARCHAR(200),
    City            VARCHAR(50),
    State           VARCHAR(50),
    PostalCode      VARCHAR(10),
    Country         VARCHAR(50) DEFAULT 'USA',
    CustomerSegment VARCHAR(20), -- Premium, Standard, Budget
    CreatedDate     DATETIME DEFAULT GETDATE()
);

-- Dimension: Store / Region
CREATE TABLE Dim_Store (
    StoreID         INT IDENTITY(1,1) PRIMARY KEY,
    StoreName       VARCHAR(100) NOT NULL,
    StoreType       VARCHAR(20), -- Online, Retail, Warehouse
    Address         VARCHAR(200),
    City            VARCHAR(50),
    State           VARCHAR(50),
    PostalCode      VARCHAR(10),
    Region          VARCHAR(50), -- Northeast, Southeast, Midwest, Southwest, West
    Country         VARCHAR(50) DEFAULT 'USA',
    ManagerName     VARCHAR(100),
    OpenDate        DATE,
    IsActive        BIT DEFAULT 1
);

-- Fact: Sales
CREATE TABLE Fact_Sales (
    SalesID         BIGINT IDENTITY(1,1) PRIMARY KEY,
    OrderDateKey    INT NOT NULL,
    ShipDateKey     INT,
    CustomerID      INT NOT NULL,
    ProductID       INT NOT NULL,
    StoreID         INT NOT NULL,
    OrderID         VARCHAR(50) NOT NULL,
    OrderLineNum    INT NOT NULL,
    Quantity        INT NOT NULL,
    UnitPrice       DECIMAL(10,2) NOT NULL,
    Discount        DECIMAL(5,2) DEFAULT 0,
    TotalAmount     DECIMAL(12,2) NOT NULL,
    CostAmount      DECIMAL(12,2),
    ProfitAmount    DECIMAL(12,2),
    ProfitMargin    AS (TotalAmount - CostAmount) / NULLIF(TotalAmount, 0) PERSISTED,
    PaymentMethod   VARCHAR(20), -- Credit Card, Cash, PayPal, etc.
    OrderStatus     VARCHAR(20) DEFAULT 'Completed', -- Completed, Returned, Pending

    CONSTRAINT FK_Sales_OrderDate FOREIGN KEY (OrderDateKey) REFERENCES Dim_Date(DateKey),
    CONSTRAINT FK_Sales_ShipDate  FOREIGN KEY (ShipDateKey)  REFERENCES Dim_Date(DateKey),
    CONSTRAINT FK_Sales_Customer  FOREIGN KEY (CustomerID)   REFERENCES Dim_Customer(CustomerID),
    CONSTRAINT FK_Sales_Product   FOREIGN KEY (ProductID)    REFERENCES Dim_Product(ProductID),
    CONSTRAINT FK_Sales_Store     FOREIGN KEY (StoreID)      REFERENCES Dim_Store(StoreID)
);

-- Fact: Returns
CREATE TABLE Fact_Returns (
    ReturnID        BIGINT IDENTITY(1,1) PRIMARY KEY,
    SalesID         BIGINT NOT NULL,
    ReturnDateKey   INT NOT NULL,
    ReturnReason    VARCHAR(100),
    RefundAmount    DECIMAL(12,2) NOT NULL,
    ReturnQuantity  INT NOT NULL,
    ReturnStatus    VARCHAR(20) DEFAULT 'Pending', -- Pending, Approved, Rejected

    CONSTRAINT FK_Returns_Sales FOREIGN KEY (SalesID) REFERENCES Fact_Sales(SalesID),
    CONSTRAINT FK_Returns_Date  FOREIGN KEY (ReturnDateKey) REFERENCES Dim_Date(DateKey)
);

-- Indexes for performance
CREATE INDEX IX_Fact_Sales_OrderDate ON Fact_Sales(OrderDateKey);
CREATE INDEX IX_Fact_Sales_Product  ON Fact_Sales(ProductID);
CREATE INDEX IX_Fact_Sales_Customer ON Fact_Sales(CustomerID);
CREATE INDEX IX_Fact_Sales_Store    ON Fact_Sales(StoreID);
CREATE INDEX IX_Dim_Product_Category ON Dim_Product(Category);
CREATE INDEX IX_Dim_Store_Region     ON Dim_Store(Region);
