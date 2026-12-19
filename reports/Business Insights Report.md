# DataPilot Analytics
## E-Commerce Sales & Profitability Intelligence
### Business Insights Report

**Project type:** Synthetic portfolio case study
**Analysis period:** January-December 2025
**Tools:** Python, PostgreSQL, SQL, Power BI

---

## 1. Executive Summary

This project analyzes e-commerce sales, customer purchasing activity, product performance, and estimated gross profitability using a synthetic e-commerce dataset.

The cleaned dataset contains 5,000 orders, 1,500 customers, 50 products, and 12,539 order-item records. Completed sales account for 4,356 orders, 1,414 customers, and 32,980 units sold.

### Key findings

- Net sales: 8,021,701.11
- Estimated gross profit: 3,434,772.08
- Estimated gross margin: 42.82%
- Average order value: 1,841.53
- Repeat customer rate: 82.81%

Sports generated the highest net sales and estimated gross profit among the product categories. Beauty achieved the highest estimated gross margin among the established categories.

The analysis also identifies substantial differences in product-level profitability and monthly sales performance.

## 2. Revenue and Profitability Overview

| Metric | Result |
|---|---:|
| Gross sales | 8,641,618.64 |
| Discounts | 619,917.53 |
| Net sales | 8,021,701.11 |
| Estimated COGS | 4,586,929.03 |
| Estimated gross profit | 3,434,772.08 |
| Estimated gross margin | 42.82% |
| Average order value | 1,841.53 |

Discounts account for approximately 7.17% of gross sales.

The overall estimated gross margin indicates that approximately 42.82% of net sales remains after estimated product costs, before operating expenses and other business costs.

## 3. Category Profitability

| Category | Net sales | Estimated gross profit | Margin |
|---|---:|---:|---:|
| Sports | 2,643,338.14 | 1,127,601.41 | 42.66% |
| Beauty | 1,908,929.78 | 847,933.06 | 44.42% |
| Home & Kitchen | 1,568,483.19 | 648,349.57 | 41.34% |
| Clothing | 1,090,430.96 | 475,374.36 | 43.60% |
| Electronics | 610,095.80 | 236,186.26 | 38.71% |
| Needs Review | 200,423.23 | 99,327.41 | 49.56% |

**Key observations:**

- Sports is the largest category by net sales and estimated gross profit.
- Beauty has the highest estimated gross margin among the established categories.
- Electronics has the lowest estimated gross margin among the established categories.
- Home & Kitchen generates the third-highest estimated gross profit.
- The Needs Review category contains two products whose original category classification requires further investigation. Its margin should therefore be interpreted cautiously.

**Business implication:** Category-level decisions should consider both revenue contribution and profitability. The category generating the most sales does not necessarily have the highest margin.

## 4. Product-Level Performance

### Highest estimated gross profit

| Product | Estimated gross profit | Margin |
|---|---:|---:|
| Face Cleanser Model 45 | 185,465.11 | 54.29% |
| Desk Lamp Model 37 | 177,311.24 | 57.27% |
| Water Bottle Model 21 | 135,527.98 | 57.89% |
| Moisturizer Model 10 | 135,243.88 | 45.33% |
| Backpack Model 7 | 134,894.70 | 57.63% |

Face Cleanser Model 45 leads the product ranking by estimated gross profit, while Water Bottle Model 21 has a higher estimated gross margin within this group.

### Products with the lowest estimated gross profit

| Product | Estimated gross profit | Margin |
|---|---:|---:|
| Cotton T-Shirt Model 6 | 7,746.82 | 55.74% |
| Coffee Maker Model 46 | 8,162.26 | 44.05% |
| Wireless Headphones Model 30 | 8,648.68 | 38.68% |
| Smart Watch Model 1 | 9,255.93 | 32.14% |
| Sunscreen Model 49 | 10,193.71 | 59.83% |

These products have the lowest estimated gross-profit contributions in the product ranking. However, low estimated gross profit does not necessarily mean low gross margin.

For example, Sunscreen Model 49 has a relatively high estimated gross margin despite appearing among the lowest products by absolute estimated gross profit.

**Business implication:** Product decisions should consider estimated gross profit, gross margin, sales volume, and revenue contribution together. Low-profit products warrant investigation rather than automatic discontinuation.

## 5. Customer Intelligence

| Metric | Result |
|---|---:|
| Completed customers | 1,414 |
| Repeat customers | 1,171 |
| One-time customers | 243 |
| Repeat customer rate | 82.81% |
| Average completed orders per customer | 3.08 |

The repeat customer rate indicates that repeat purchasing represents a substantial part of completed customer activity in this dataset.

Potential action: investigate the 243 one-time customers and evaluate opportunities for follow-up campaigns, relevant product recommendations, and customer reactivation.

The repeat customer rate should not be confused with cohort retention. Cohort analysis examines customer activity over subsequent months after the initial purchase period.

## 6. Monthly Sales and Profitability

Monthly performance varied throughout 2025.

- Highest monthly net sales: 803,623.63 in January.
- Lowest monthly net sales: 521,139.40 in June.
- Highest monthly estimated gross margin: 43.65% in April.
- Lowest monthly estimated gross margin: 41.99% in May.
- Annual estimated gross margin: 42.82%.

Monthly net sales recovered after June, reaching 731,220.28 in December.

Estimated gross margin remained within a relatively narrow range, between 41.99% and 43.65%, indicating comparatively stable product-level gross profitability despite fluctuations in monthly sales.

Month-over-month revenue growth was strongest in July at 38.91%, following the June decline. February recorded a decline of 24.95% compared with January.

The dataset does not establish the causes of these fluctuations.

## 7. Data Quality and Validation

The ETL process cleaned and validated the source data before loading it into PostgreSQL.

### Final cleaned dataset

| Dataset | Cleaned records |
|---|---:|
| Customers | 1,500 |
| Products | 50 |
| Orders | 5,000 |
| Order items | 12,539 |

### Quarantined records

A total of 85 records were quarantined because of invalid or missing critical sales values.

| Issue | Records |
|---|---:|
| Missing or invalid discount | 35 |
| Missing or invalid unit price | 30 |
| Negative quantity | 10 |
| Zero quantity | 10 |
| **Total** | **85** |

These records were excluded from the relevant cleaned sales dataset rather than having missing or invalid values silently replaced with invented figures.

### Product cost validation

- Total products: 50
- Products with unit costs: 50
- Products with missing unit costs: 0
- Products with invalid unit costs: 0
- Products with list prices: 50
- Products where unit cost exceeds list price: 0

Two products were classified as Needs Review because of category classification conflicts. They were retained for analysis with an explicit review classification.

## 8. Business Recommendations

1. **Protect high-profit products:** Monitor availability, pricing, and sales performance of products such as Face Cleanser Model 45 and Desk Lamp Model 37.

2. **Investigate low-profit contributions:** Review sales volume, pricing, discounting, and sourcing costs for products with the lowest estimated gross-profit contributions.

3. **Evaluate category strategy:** Sports drives the largest estimated gross profit, while Beauty offers the highest established-category gross margin.

4. **Review Electronics profitability:** Electronics has the lowest established-category gross margin. Investigate its product mix, cost structure, pricing, and discount patterns.

5. **Develop customer reactivation initiatives:** Examine the purchasing history of one-time customers and evaluate targeted repeat-purchase campaigns.

6. **Monitor monthly profitability:** Track net sales, estimated COGS, gross profit, and gross margin together rather than relying on revenue alone.

7. **Resolve product classification issues:** Investigate the two products assigned to Needs Review before using their category results for operational decisions.

## 9. Methodology and Limitations

- Raw data was profiled, cleaned, deduplicated, and reconciled using Python.
- Records with missing critical sales values and invalid quantities were quarantined rather than assigned invented values.
- PostgreSQL was used for data storage, transformation, validation, and analytical queries.
- SQL views and business-analysis queries were used to calculate sales, customer, product, and profitability metrics.
- Power BI was used to create interactive reporting pages.
- Completed orders were used for recognized sales analysis.
- Estimated COGS was calculated using product unit cost multiplied by units sold.
- Product costs are assumed to be representative of the analyzed sales period; historical cost changes are not modeled.
- Estimated gross profit excludes operating expenses, fulfillment costs, taxes, and other expenses.
- Small differences between some category, monthly, and overall totals may occur because aggregated values are rounded to two decimal places. Overall profitability is reconciled using the transaction-level calculation.
- The dataset is synthetic and does not represent an actual client or verified business.

**All monetary values are expressed in dataset monetary units; the dataset does not specify a currency.**

---

## Conclusion

This project demonstrates an end-to-end analytics workflow, from raw data quality assessment and ETL through PostgreSQL-based business analysis and interactive Power BI reporting.

The analysis provides insights into category performance, product economics, customer purchasing behavior, and monthly profitability.

It also demonstrates the importance of data validation, transparent assumptions, and financial reconciliation when developing business intelligence solutions.