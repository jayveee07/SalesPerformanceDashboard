# Sales Performance Dashboard — Setup Guide

## Overview
End-to-end retail sales analytics solution using PostgreSQL (Railway), Power BI, and Excel.

## Prerequisites
- Power BI Desktop (free)
- Railway account (free tier PostgreSQL, 500MB)
- Python 3.7+ (for data generation)
- Excel 2016+

## Setup Steps

### 1. Generate Data
```bash
pip install pandas numpy
python python/load_data.py
```
Output: `data/dim_product.csv`, `data/dim_customer.csv`, `data/dim_store.csv`, `data/fact_sales.csv`

### 2. Create Railway PostgreSQL Database
1. Go to [railway.app](https://railway.app)
2. New Project → Provision PostgreSQL
3. Copy the connection string from the dashboard

### 3. Database Setup (via Railway CLI or psql)
```bash
# Option A — Railway CLI
railway run

# Option B — psql
psql "$RAILWAY_DATABASE_URL" -f sql/postgresql/01_create_tables.sql
psql "$RAILWAY_DATABASE_URL" -f sql/postgresql/02_populate_date_dim.sql
```

### 4. Load Data
```bash
# Using psql COPY (run from project root)
psql "$RAILWAY_DATABASE_URL" -c "\COPY Dim_Product FROM 'data/dim_product.csv' CSV HEADER"
psql "$RAILWAY_DATABASE_URL" -c "\COPY Dim_Customer FROM 'data/dim_customer.csv' CSV HEADER"
psql "$RAILWAY_DATABASE_URL" -c "\COPY Dim_Store FROM 'data/dim_store.csv' CSV HEADER"
psql "$RAILWAY_DATABASE_URL" -c "\COPY Fact_Sales FROM 'data/fact_sales.csv' CSV HEADER"
```

### 5. Create Views (Optional)
```bash
psql "$RAILWAY_DATABASE_URL" -f sql/postgresql/04_views.sql
```

### 6. Power BI Connection
1. Open Power BI Desktop
2. **Get Data** → **PostgreSQL database**
3. Enter Railway connection details:
   - Server: `containers-us-west-x.railway.app`
   - Port: `6543` (from Railway dashboard)
   - Database: `railway`
   - Username/Password: from Railway dashboard
4. Import mode recommended (PostgreSQL serverless has latency)
5. Build relationships per `powerbi\model\data_model.txt`
6. Create measures from `powerbi\dax\*.txt`
7. Arrange visuals per `powerbi\model\dashboard_layout.txt`

### 7. DAX Measures
Copy-paste measures from `powerbi\dax\` into Power BI:
- `00_Base_Measures.txt` — Required by all pages
- `01_Executive_Summary.txt`
- `02_Product_Analysis.txt`
- `03_Regional_Analysis.txt`
- `04_Customer_Analysis.txt`

### 8. Verify Queries
Run any query from `sql/postgresql/03_queries.sql` in Power BI or psql to validate.

## Deployment
1. Publish to Power BI Service
2. Set up gateway or cloud connection to Railway
3. Schedule daily dataset refresh
4. Set up row-level security (RLS) by Region if needed

## File Structure
```
SalesPerformanceD/
├── sql/
│   ├── postgresql/      # PostgreSQL DDL, queries, views
│   └── schema/          # (T-SQL version, for reference)
├── powerbi/
│   ├── dax/             # DAX measures by dashboard page
│   └── model/           # Data model & layout docs
├── python/
│   └── load_data.py     # Synthetic data generator
├── excel/               # Data prep templates
├── data/                # Generated CSV files (gitignored)
└── docs/                # Documentation
```
