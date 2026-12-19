-- DataPilot Analytics | E-Commerce Sales Intelligence
-- 03 - Data validation and reconciliation
-- Run after importing data and creating the relevant views.
-- Includes row counts, category standardization, status checks,
-- product cost coverage and overall profitability reconciliation.

SELECT 'customers' AS table_name, COUNT(*) AS total_rows
FROM analytics.customers

UNION ALL

SELECT 'products', COUNT(*)
FROM analytics.products

UNION ALL

SELECT 'orders', COUNT(*)
FROM analytics.orders

UNION ALL

SELECT 'order_items', COUNT(*)
FROM analytics.order_items;

SELECT category, COUNT(*)
FROM analytics.products
GROUP BY category
ORDER BY category;


SELECT 'completed' AS status, COUNT(*) AS item_lines
FROM analytics.vw_completed_sales

UNION ALL

SELECT 'cancelled', COUNT(*)
FROM analytics.vw_cancelled_items

UNION ALL

SELECT 'refunded', COUNT(*)
FROM analytics.vw_refunded_items;

SELECT *
FROM analytics.vw_sales_kpis;


SELECT
    COUNT(*) AS total_products,

    COUNT(unit_cost) AS products_with_unit_cost,

    COUNT(*) FILTER (
        WHERE unit_cost IS NULL
    ) AS products_missing_unit_cost,

    COUNT(*) FILTER (
        WHERE unit_cost <= 0
    ) AS products_with_invalid_unit_cost,

    COUNT(list_price) AS products_with_list_price,

    COUNT(*) FILTER (
        WHERE unit_cost > list_price
    ) AS products_where_cost_exceeds_list_price

FROM analytics.products;

SELECT
    category,
    COUNT(*) AS total_products,
    COUNT(unit_cost) AS products_with_cost,
    ROUND(AVG(unit_cost), 2) AS average_unit_cost,
    ROUND(AVG(list_price), 2) AS average_list_price
FROM analytics.products
GROUP BY category
ORDER BY category;


SELECT
    ROUND(SUM(s.net_sales), 2) AS net_sales,
    ROUND(SUM(s.quantity * p.unit_cost), 2) AS estimated_cogs,
    ROUND(
        SUM(s.net_sales) - SUM(s.quantity * p.unit_cost), 2
    ) AS estimated_gross_profit,
    ROUND(
        100.0 * (
            SUM(s.net_sales) - SUM(s.quantity * p.unit_cost)
        ) / NULLIF(SUM(s.net_sales), 0),
        2
    ) AS estimated_gross_margin_pct
FROM analytics.vw_completed_sales s
JOIN analytics.products p
    ON s.product_id = p.product_id;