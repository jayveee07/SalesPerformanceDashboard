# 📊 Sales Performance Dashboard

> **End-to-end retail sales analytics solution** | SQL · Power BI · Python · Excel

[![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?style=flat&logo=power-bi&logoColor=black)](https://powerbi.microsoft.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat&logo=postgresql&logoColor=white)](https://railway.app)
[![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

---

## ✨ Features

| Dashboard Page | Key Metrics | Charts |
|---|---|---|
| **Executive Summary** | Revenue, Profit, Orders, AOV, Customers, Margin % | Line chart, Donut, Scatter |
| **Product Analysis** | Top products, Category breakdown, Profit margins | Bar chart, Stacked bar, Tables |
| **Regional Analysis** | Revenue by region, Store rankings, Customers | Horizontal bar, Detail tables |
| **Customer Analysis** | Segments, Top customers, State distribution | Pie chart, Bar chart, Tables |

### Interactive Filters
- Year, Category, Region, Customer Segment dropdowns
- Product search bar with live filtering
- Active filter tags display
- Real-time chart & table updates

### Tech Stack
- **Database:** PostgreSQL (Railway) / SQL Server
- **Visualization:** Power BI Desktop, Matplotlib + CustomTkinter
- **Data Engineering:** Python (Pandas, NumPy)
- **Schema:** Star Schema (4 dimensions, 2 facts)

---

## 🏗️ Architecture

```
┌─────────────┐     ┌──────────────────┐     ┌──────────────────┐
│   Kaggle/   │ ──▶ │   PostgreSQL    │ ──▶ │   Power BI      │
│  Raw Data   │     │  (Railway/Azure)│     │   Dashboard     │
└─────────────┘     └──────────────────┘     └──────────────────┘
       │                      │                        │
       ▼                      ▼                        ▼
┌─────────────┐     ┌──────────────────┐     ┌──────────────────┐
│   Python    │     │   T-SQL / PL/   │     │  DAX Measures   │
│  Data Gen   │     │  pgSQL Queries   │     │  + Visuals      │
└─────────────┘     └──────────────────┘     └──────────────────┘
```

### Data Model (Star Schema)
```
Dim_Date ◀──── Fact_Sales ────▶ Dim_Product
                     │
               Fact_Returns
                     │
              Dim_Customer    Dim_Store
```

---

## 🚀 Quick Start

### 1. Generate Sample Data
```bash
pip install pandas numpy
python python/load_data.py
```
Creates ~104K sales records across 200 products, 5,000 customers, and 50 stores.

### 2. Run Python Dashboard
```bash
pip install customtkinter matplotlib
python python/interactive_dashboard.py
```
Launches the interactive admin panel with filters and 4 analysis pages.

### 3. Power BI Dashboard
1. Open `powerbi/Sample1.pbix` in Power BI Desktop
2. **Get Data** → PostgreSQL → connect to Railway (or CSV)
3. Build relationships per `powerbi/model/data_model.txt`
4. Paste DAX measures from `powerbi/dax/*.txt`
5. Arrange visuals per `powerbi/model/dashboard_layout.txt`

### 4. Database Setup (Optional — PostgreSQL)
```bash
psql "$DATABASE_URL" -f sql/postgresql/01_create_tables.sql
psql "$DATABASE_URL" -f sql/postgresql/02_populate_date_dim.sql
psql "$DATABASE_URL" -c "\COPY dim_product FROM 'data/dim_product.csv' CSV HEADER"
psql "$DATABASE_URL" -c "\COPY dim_customer FROM 'data/dim_customer.csv' CSV HEADER"
psql "$DATABASE_URL" -c "\COPY dim_store FROM 'data/dim_store.csv' CSV HEADER"
psql "$DATABASE_URL" -c "\COPY dim_date FROM 'data/dim_date.csv' CSV HEADER"
psql "$DATABASE_URL" -c "\COPY fact_sales FROM 'data/fact_sales.csv' CSV HEADER"
```

---

## 📁 Project Structure

```
SalesPerformanceD/
├── data/              # Generated CSV files (5 datasets)
├── docs/              # Setup guide & documentation
├── excel/             # Data prep templates
├── powerbi/
│   ├── dax/           # DAX measures (5 files by dashboard page)
│   ├── model/         # Data model & layout specs
│   └── Sample1.pbix   # Compiled Power BI report
├── python/
│   ├── load_data.py              # Synthetic data generator
│   └── interactive_dashboard.py  # Python desktop app (filters + charts)
├── sql/
│   ├── postgresql/    # PostgreSQL schema, queries, views
│   ├── queries/       # T-SQL analysis queries
│   ├── schema/        # T-SQL DDL scripts
│   └── views/         # T-SQL reusable views
└── README.md
```

---

## 📊 DAX Measures

| Category | Measures |
|---|---|
| **Base** | Total Revenue, Total Profit, Total Orders, Total Customers, Avg Order Value, Profit Margin % |
| **Time Intelligence** | Revenue YoY %, Revenue YTD, Profit PY, Profit YoY %, Orders PY, Rolling 12M |
| **Product** | Product Rank, Return Rate, Avg Selling Price, Top/Bottom 10 |
| **Regional** | Revenue per Store, Store Ranking, Performance Matrix (Star/Cash Cow) |
| **Customer** | RFM Score, Customer Tier (Platinum/Gold/Silver/Bronze), Churn Risk, CLV |

Full formulas in [`powerbi/dax/`](powerbi/dax/).

---

## 🔍 Sample Queries

**Monthly Sales Trend**
```sql
SELECT d.Year, d.Month, d.MonthName,
       SUM(s.TotalAmount) AS Revenue,
       SUM(s.ProfitAmount) AS Profit
FROM Fact_Sales s
JOIN Dim_Date d ON s.OrderDateKey = d.DateKey
GROUP BY d.Year, d.Month, d.MonthName
ORDER BY d.Year, d.Month;
```

**Top Customers**
```sql
SELECT c.FirstName, c.LastName,
       COUNT(DISTINCT s.OrderID) AS Orders,
       SUM(s.TotalAmount) AS TotalSpent
FROM Fact_Sales s
JOIN Dim_Customer c ON s.CustomerID = c.CustomerID
GROUP BY c.CustomerID, c.FirstName, c.LastName
ORDER BY TotalSpent DESC
LIMIT 10;
```

More queries in [`sql/`](sql/).

---

## 🛠️ Built With

- **Power BI Desktop** — Dashboard & data visualization
- **PostgreSQL 16** — Data warehouse on Railway
- **SQL Server** — Alternative T-SQL schema
- **Python 3.13** — Data generation & desktop GUI
- **CustomTkinter** — Modern Python UI framework
- **Matplotlib** — Charts & plots
- **Pandas / NumPy** — Data manipulation

---

## 📈 Portfolio Highlights

- ✅ Star schema data modeling (facts + dimensions)
- ✅ End-to-end ETL pipeline (generate → load → analyze)
- ✅ Cross-tool integration (Python → PostgreSQL → Power BI)
- ✅ Time intelligence & DAX measures
- ✅ Interactive Python GUI with real-time filtering
- ✅ SQL analytical queries (window functions, CTEs, aggregations)
- ✅ Dual database support (PostgreSQL + T-SQL)

---

## 📝 License

MIT — feel free to use for your portfolio.
