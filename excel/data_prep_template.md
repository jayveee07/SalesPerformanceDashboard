# Excel Data Preparation Template

## Purpose
Clean and structure raw Kaggle retail sales data before loading into SQL Server / Power BI.

## Files Needed

### 1. `raw_data.xlsx` — Raw Kaggle Export
- Paste raw CSV/Excel data here
- Columns expected: OrderID, Date, Customer*, Product*, Quantity, Price, Region, etc.

### 2. `dim_customer.xlsx` — Customer Dimension
| Column | Type | Description |
|--------|------|-------------|
| CustomerID | INT | Unique ID |
| FirstName | TEXT | |
| LastName | TEXT | |
| Email | TEXT | |
| Phone | TEXT | |
| Gender | TEXT | M/F |
| DateOfBirth | DATE | |
| City | TEXT | |
| State | TEXT | 2-letter code |
| Country | TEXT | Default: USA |
| CustomerSegment | TEXT | Premium / Standard / Budget |

### 3. `dim_product.xlsx` — Product Dimension
| Column | Type | Description |
|--------|------|-------------|
| ProductID | INT | Unique ID |
| ProductName | TEXT | |
| Category | TEXT | e.g. Electronics, Clothing |
| SubCategory | TEXT | |
| Brand | TEXT | |
| UnitPrice | DECIMAL | |
| CostPrice | DECIMAL | |

### 4. `dim_store.xlsx` — Store Dimension
| Column | Type | Description |
|--------|------|-------------|
| StoreID | INT | |
| StoreName | TEXT | |
| StoreType | TEXT | Online / Retail / Warehouse |
| City | TEXT | |
| State | TEXT | |
| Region | TEXT | Northeast, Southeast, etc. |
| Country | TEXT | |

### 5. `fact_sales.xlsx` — Sales Transactions
| Column | Type | Description |
|--------|------|-------------|
| OrderID | TEXT | |
| OrderLineNum | INT | Line item number |
| OrderDate | DATE | |
| CustomerID | INT | FK to Dim_Customer |
| ProductID | INT | FK to Dim_Product |
| StoreID | INT | FK to Dim_Store |
| Quantity | INT | |
| UnitPrice | DECIMAL | |
| Discount | DECIMAL | % discount (0-1) |
| TotalAmount | DECIMAL | = Quantity * UnitPrice * (1 - Discount) |
| CostAmount | DECIMAL | = Quantity * CostPrice |
| PaymentMethod | TEXT | Credit Card, Cash, PayPal |
| OrderStatus | TEXT | Completed / Returned / Pending |

## Data Cleaning Steps (Power Query / Excel)
1. Remove duplicate rows
2. Fill missing Region based on State
3. Validate date formats (MM/DD/YYYY)
4. Check for negative quantities or prices
5. Compute TotalAmount if missing
6. Split Customer Name into First/Last
7. Add surrogate keys if needed

## Power Query M Code (for reference)
```
let
    Source = Excel.Workbook(File.Contents("C:\Data\raw_sales.xlsx"), null, true),
    Sales_Table = Source{[Item="Sales",Kind="Table"]}[Data],
    #"Changed Type" = Table.TransformColumnTypes(Sales_Table,{
        {"OrderID", type text}, {"OrderDate", type date},
        {"Quantity", Int64.Type}, {"UnitPrice", type number},
        {"TotalAmount", type number}
    }),
    #"Filtered Rows" = Table.SelectRows(#"Changed Type", each [Quantity] > 0),
    #"Added Custom" = Table.AddColumn(#"Filtered Rows", "Year", each Date.Year([OrderDate]))
in
    #"Added Custom"
```
