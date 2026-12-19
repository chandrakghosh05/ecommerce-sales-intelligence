# DataPilot Analytics - E-Commerce Sales & Profitability Intelligence

An end-to-end data analytics portfolio project demonstrating data quality assessment, ETL pipeline development, PostgreSQL analysis, product profitability analysis, customer intelligence, and interactive Power BI reporting.

> **Project classification:** Synthetic portfolio case study. This project does not represent actual client data or a real company's financial performance.

## 1. Project Overview

E-commerce businesses generate large volumes of transactional data. Raw sales records alone do not provide a clear picture of revenue performance, product profitability, or customer purchasing behavior.

This project develops an end-to-end analytics workflow to transform raw e-commerce data into structured, validated, and actionable business intelligence.

### Project objectives

- Generate and assess raw transactional datasets.
- Identify duplicates, missing values, invalid records, and data inconsistencies.
- Build a Python-based ETL pipeline.
- Load cleaned datasets into PostgreSQL.
- Develop SQL views and business analysis queries.
- Evaluate sales performance, customer behavior, and product profitability.
- Build an interactive Power BI dashboard.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data generation, profiling, cleaning, and ETL |
| Pandas and NumPy | Data manipulation and analysis |
| PostgreSQL | Relational database and SQL analysis |
| SQL | Data validation, views, and business analysis |
| Power BI | Interactive business intelligence dashboard |
| Git and GitHub | Version control and project documentation |
| VS Code | Development environment |

## 3. Dataset and Data Processing

The project uses a synthetic e-commerce dataset covering January-December 2025.

### Raw dataset

| Dataset | Generated records |
|---|---:|
| Customers | 1,515 |
| Products | 53 |
| Orders | 5,020 |
| Order items | 12,650 |

### Final cleaned dataset

| Dataset | Cleaned records |
|---|---:|
| Customers | 1,500 |
| Products | 50 |
| Orders | 5,000 |
| Order items | 12,539 |

### ETL and data quality

The Python ETL pipeline performs:

- Missing-value and invalid-value checks.
- Duplicate identification and handling.
- Product-category consistency checks.
- Data type and formatting standardization.
- Validation of quantities, prices, and discounts.
- Separation of invalid records into quarantine outputs.
- Reconciliation of cleaned records and sales data.

**Quarantined records:** 85

| Issue | Records |
|---|---:|
| Missing or invalid discount | 35 |
| Missing or invalid unit price | 30 |
| Negative quantity | 10 |
| Zero quantity | 10 |
| **Total** | **85** |

Two products with unresolved category conflicts are retained under the `Needs Review` category rather than silently assigned an unsupported category.

## 4. PostgreSQL Database and SQL Analysis

Database: `datapilot_ecommerce`

The cleaned datasets are loaded into the `analytics` schema.

### SQL structure

- `01_schema.sql` - Database schema and table definitions.
- `02_views.sql` - Reusable analytical views.
- `03_data_validation.sql` - Data quality and validation queries.
- `04_business_analysis.sql` - Business analysis queries.

### Analytical views

The project includes views for:

- Completed sales, cancelled items, and refunded items.
- Overall sales KPIs.
- Customer performance.
- Product performance and product economics.
- Monthly sales and profitability.
- Monthly business performance.

### Business analysis

SQL analysis covers:

- Overall and category-level sales performance.
- Customer purchasing frequency and repeat-customer behavior.
- Top and bottom products by sales and estimated gross profit.
- Revenue concentration and Pareto analysis.
- Monthly revenue trends and month-over-month changes.
- Customer cohort retention.
- Product cost and pricing validation.
- Overall and category-level profitability.

## 5. Key Business Findings

The following results are calculated from the cleaned synthetic dataset. Monetary figures are expressed in **dataset currency units**; no real-world currency is implied.

### Overall sales KPIs

| KPI | Result |
|---|---:|
| Completed orders | 4,356 |
| Customers with completed sales | 1,414 |
| Completed sales item lines | 10,969 |
| Units sold | 32,980 |
| Gross sales | 8,641,618.64 |
| Discounts | 619,917.53 |
| Net sales | 8,021,701.11 |
| Average order value | 1,841.53 |

### Overall profitability

| Metric | Result |
|---|---:|
| Net sales | 8,021,701.11 |
| Estimated cost of goods sold | 4,586,929.03 |
| Estimated gross profit | 3,434,772.08 |
| Estimated gross margin | 42.82% |

Profitability is estimated using the product unit costs in the synthetic dataset. It is not audited or actual company profit.

### Category performance

| Category | Net sales | Estimated gross profit | Gross margin |
|---|---:|---:|---:|
| Sports | 2,643,338.14 | 1,127,601.41 | 42.66% |
| Beauty | 1,908,929.78 | 847,933.06 | 44.42% |
| Home & Kitchen | 1,568,483.19 | 648,349.57 | 41.34% |
| Clothing | 1,090,430.96 | 475,374.36 | 43.60% |
| Electronics | 610,095.80 | 236,186.26 | 38.71% |
| Needs Review | 200,423.23 | 99,327.41 | 49.56% |

Key observations:

- Sports generated the highest net sales and estimated gross profit.
- Beauty had the highest gross margin among the established product categories.
- Electronics had the lowest gross margin among the established categories.
- The `Needs Review` category should be interpreted cautiously because its product classifications are unresolved.

### Customer intelligence

| Metric | Result |
|---|---:|
| Customers | 1,414 |
| Repeat customers | 1,171 |
| One-time customers | 243 |
| Repeat-customer rate | 82.81% |
| Average orders per customer | 3.08 |

### Product profitability

Selected findings from product-level estimated gross profit analysis:

- Highest estimated gross profit: Face Cleanser Model 45 - 185,465.11.
- Highest estimated gross margin among the listed products: Water Bottle Model 21 - 57.89%.
- Lowest estimated gross profit: Cotton T-Shirt Model 6 - 7,746.82.
- The top 10 products contributed approximately 36.92% of total product-level net sales.

### Monthly performance

Monthly net sales were analyzed across all 12 months of 2025.

- Highest monthly net sales: January - 803,623.63.
- Lowest monthly net sales: June - 521,139.40.
- Largest positive month-over-month change: July - 38.91%.
- Largest negative month-over-month change: February - 24.95%.
- Highest monthly estimated gross margin: April - 43.65%.
- Lowest monthly estimated gross margin: May - 41.99%.

## 6. Power BI Dashboard

The Power BI report contains two interactive pages.

### Executive Overview

- Overall sales KPI cards.
- Monthly net sales and estimated gross profit trends.
- Category-level estimated gross profit.
- Date and category slicers.

### Product Intelligence

- Top 10 products by estimated gross profit.
- Bottom 10 products by estimated gross profit.
- Top 10 products by estimated gross margin.
- Product profitability detail table.
- Synchronized date and category slicers.

Power BI file: `powerbi/ecommerce_sales_intelligence.pbix`

## 7. Business Recommendations

Based on the synthetic analysis:

1. **Prioritize high-performing categories:** Sports contributes the largest sales and estimated gross profit.
2. **Review low-margin products:** Investigate Electronics pricing and product costs.
3. **Protect profitable products:** Monitor the products generating strong estimated gross profit and margin.
4. **Investigate weaker products:** Review products with low estimated gross profit before making pricing or assortment decisions.
5. **Monitor customer retention:** Track repeat purchasing behavior and cohort retention over time.
6. **Improve data quality:** Resolve product-category conflicts and prevent invalid transaction values from entering analytical datasets.

These are analytical recommendations based on the generated case study, not conclusions about a real business.

## 8. Project Structure

```text
Ecommerce_Sales_Intelligence/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── quarantine/
│
├── documentation/
│
├── powerbi/
│   └── ecommerce_sales_intelligence.pbix
│
├── python/
│   ├── audit_data.py
│   ├── environment_test.py
│   ├── etl_clean.py
│   ├── generate_data.py
│   ├── profile_data.py
│   └── review_duplicates.py
│
├── reports/
│   ├── Business Insights Report.md
│   └── sql_outputs/
│
├── sql/
│   ├── 01_schema.sql
│   ├── 02_views.sql
│   ├── 03_data_validation.sql
│   └── 04_business_analysis.sql
│
├── .gitignore
├── README.md
└── requirements.txt
```

## 9. Environment Setup

Create and activate a Python virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Run the environment verification script:

```powershell
python .\python\environment_test.py
```

## 10. Database Setup

Create a PostgreSQL database named:

```sql
CREATE DATABASE datapilot_ecommerce;
```

Run the SQL files in the following order:

1. `sql/01_schema.sql`
2. Load the cleaned datasets into the database.
3. `sql/02_views.sql`
4. `sql/03_data_validation.sql`
5. `sql/04_business_analysis.sql`

The Python ETL pipeline and SQL scripts are included to demonstrate the processing and analytical workflow. Database connection credentials should be configured locally and must not be committed to the repository.

## 11. Limitations

- The dataset is synthetic and generated for portfolio demonstration.
- Monetary values use dataset currency units and do not represent a real currency.
- Product costs are used to estimate gross profit; operational expenses, taxes, shipping, and other business costs are not included.
- Product-category conflicts are retained under `Needs Review` and require further validation.
- Findings and recommendations should not be interpreted as actual commercial performance.

## 12. Author and Project Purpose

DataPilot Analytics is a portfolio project demonstrating practical skills in data analysis, data engineering fundamentals, SQL, Python, PostgreSQL, data quality, business intelligence, and Power BI reporting.

The objective is to demonstrate an end-to-end analytical workflow: from raw data generation and quality assessment to database analysis, business insights, and dashboard reporting.