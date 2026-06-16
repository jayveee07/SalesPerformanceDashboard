-- ============================================================
-- Sales Performance Dashboard - PostgreSQL Schema (Railway)
-- ============================================================

-- Dimension: Date
CREATE TABLE Dim_Date (
    DateKey         INTEGER PRIMARY KEY,
    FullDate        DATE NOT NULL,
    Year            INTEGER NOT NULL,
    Quarter         INTEGER NOT NULL,
    QuarterName     CHAR(2) NOT NULL,
    Month           INTEGER NOT NULL,
    MonthName       VARCHAR(10) NOT NULL,
    MonthShortName  CHAR(3) NOT NULL,
    Day             INTEGER NOT NULL,
    DayOfWeek       INTEGER NOT NULL,
    DayName         VARCHAR(10) NOT NULL,
    IsWeekend       BOOLEAN NOT NULL DEFAULT FALSE,
    IsHoliday       BOOLEAN NOT NULL DEFAULT FALSE
);

-- Dimension: Product
CREATE TABLE Dim_Product (
    ProductID       SERIAL PRIMARY KEY,
    ProductName     VARCHAR(100) NOT NULL,
    Category        VARCHAR(50) NOT NULL,
    SubCategory     VARCHAR(50),
    Brand           VARCHAR(50),
    UnitPrice       DECIMAL(10,2) NOT NULL,
    CostPrice       DECIMAL(10,2),
    SupplierID      INTEGER,
    CreatedDate     TIMESTAMP DEFAULT NOW()
);

-- Dimension: Customer
CREATE TABLE Dim_Customer (
    CustomerID      SERIAL PRIMARY KEY,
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
    CustomerSegment VARCHAR(20),
    CreatedDate     TIMESTAMP DEFAULT NOW()
);

-- Dimension: Store
CREATE TABLE Dim_Store (
    StoreID         SERIAL PRIMARY KEY,
    StoreName       VARCHAR(100) NOT NULL,
    StoreType       VARCHAR(20),
    Address         VARCHAR(200),
    City            VARCHAR(50),
    State           VARCHAR(50),
    PostalCode      VARCHAR(10),
    Region          VARCHAR(50),
    Country         VARCHAR(50) DEFAULT 'USA',
    ManagerName     VARCHAR(100),
    OpenDate        DATE,
    IsActive        BOOLEAN DEFAULT TRUE
);

-- Fact: Sales
CREATE TABLE Fact_Sales (
    SalesID         BIGSERIAL PRIMARY KEY,
    OrderDateKey    INTEGER NOT NULL,
    ShipDateKey     INTEGER,
    CustomerID      INTEGER NOT NULL,
    ProductID       INTEGER NOT NULL,
    StoreID         INTEGER NOT NULL,
    OrderID         VARCHAR(50) NOT NULL,
    OrderLineNum    INTEGER NOT NULL,
    Quantity        INTEGER NOT NULL,
    UnitPrice       DECIMAL(10,2) NOT NULL,
    Discount        DECIMAL(5,2) DEFAULT 0,
    TotalAmount     DECIMAL(12,2) NOT NULL,
    CostAmount      DECIMAL(12,2),
    ProfitAmount    DECIMAL(12,2) GENERATED ALWAYS AS (TotalAmount - CostAmount) STORED,
    PaymentMethod   VARCHAR(20),
    OrderStatus     VARCHAR(20) DEFAULT 'Completed',

    CONSTRAINT FK_Sales_OrderDate FOREIGN KEY (OrderDateKey) REFERENCES Dim_Date(DateKey),
    CONSTRAINT FK_Sales_ShipDate  FOREIGN KEY (ShipDateKey)  REFERENCES Dim_Date(DateKey),
    CONSTRAINT FK_Sales_Customer  FOREIGN KEY (CustomerID)   REFERENCES Dim_Customer(CustomerID),
    CONSTRAINT FK_Sales_Product   FOREIGN KEY (ProductID)    REFERENCES Dim_Product(ProductID),
    CONSTRAINT FK_Sales_Store     FOREIGN KEY (StoreID)      REFERENCES Dim_Store(StoreID)
);

-- Fact: Returns
CREATE TABLE Fact_Returns (
    ReturnID        BIGSERIAL PRIMARY KEY,
    SalesID         BIGINT NOT NULL,
    ReturnDateKey   INTEGER NOT NULL,
    ReturnReason    VARCHAR(100),
    RefundAmount    DECIMAL(12,2) NOT NULL,
    ReturnQuantity  INTEGER NOT NULL,
    ReturnStatus    VARCHAR(20) DEFAULT 'Pending',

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
