-- DataPilot Analytics | E-Commerce Sales Intelligence
-- 02 - Analytical views
-- Run after 01_schema.sql and after importing the cleaned CSV files.
-- Contains reusable sales, customer, product and profitability views.

CREATE OR REPLACE VIEW analytics.vw_completed_sales AS
SELECT
    oi.order_item_id,
    oi.order_id,
    o.customer_id,
    oi.product_id,
    o.order_date,
    p.category,
    oi.quantity,
    oi.unit_price,
    oi.discount_pct,
    oi.gross_sales,
    oi.discount_amount,
    oi.net_sales
FROM analytics.order_items oi
INNER JOIN analytics.orders o
    ON oi.order_id = o.order_id
INNER JOIN analytics.products p
    ON oi.product_id = p.product_id
WHERE o.status = 'completed';

CREATE OR REPLACE VIEW analytics.vw_cancelled_items AS
SELECT
    oi.*,
    o.customer_id,
    o.order_date
FROM analytics.order_items oi
JOIN analytics.orders o
    ON oi.order_id = o.order_id
WHERE o.status = 'cancelled';

CREATE OR REPLACE VIEW analytics.vw_refunded_items AS
SELECT
    oi.*,
    o.customer_id,
    o.order_date
FROM analytics.order_items oi
JOIN analytics.orders o
    ON oi.order_id = o.order_id
WHERE o.status = 'refunded';

CREATE OR REPLACE VIEW analytics.vw_sales_kpis AS
SELECT
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers,
    COUNT(*) AS total_order_items,
    SUM(quantity) AS units_sold,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS total_discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(
        SUM(net_sales) / NULLIF(COUNT(DISTINCT order_id), 0),
        2
    ) AS average_order_value
FROM analytics.vw_completed_sales;


CREATE OR REPLACE VIEW analytics.vw_customer_performance AS
SELECT
    customer_id,
    COUNT(DISTINCT order_id) AS completed_orders,
    SUM(net_sales) AS lifetime_net_sales,
    SUM(quantity) AS total_units_purchased,
    MIN(order_date) AS first_purchase_date,
    MAX(order_date) AS last_purchase_date,
    ROUND(
        SUM(net_sales) /
        NULLIF(COUNT(DISTINCT order_id), 0),
        2
    ) AS customer_aov
FROM analytics.vw_completed_sales
GROUP BY customer_id;


CREATE OR REPLACE VIEW analytics.vw_product_performance AS
SELECT
    p.product_id,
    p.product_name,
    p.category,
    COUNT(DISTINCT s.order_id) AS total_orders,
    SUM(s.quantity) AS units_sold,
    ROUND(SUM(s.gross_sales), 2) AS gross_sales,
    ROUND(SUM(s.discount_amount), 2) AS discounts,
    ROUND(SUM(s.net_sales), 2) AS net_sales
FROM analytics.products p
LEFT JOIN analytics.vw_completed_sales s
    ON p.product_id = s.product_id
GROUP BY
    p.product_id,
    p.product_name,
    p.category;


CREATE OR REPLACE VIEW analytics.vw_monthly_sales AS
SELECT
    DATE_TRUNC('month', order_date)::DATE AS sales_month,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS unique_customers,
    SUM(quantity) AS units_sold,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales
FROM analytics.vw_completed_sales
GROUP BY DATE_TRUNC('month', order_date)::DATE;



CREATE OR REPLACE VIEW analytics.vw_product_economics AS
SELECT
    p.product_id,
    p.product_name,
    p.category,

    COUNT(DISTINCT s.order_id) AS total_orders,
    COALESCE(SUM(s.quantity), 0) AS units_sold,

    ROUND(COALESCE(SUM(s.gross_sales), 0), 2) AS gross_sales,
    ROUND(COALESCE(SUM(s.discount_amount), 0), 2) AS discounts,
    ROUND(COALESCE(SUM(s.net_sales), 0), 2) AS net_sales,

    ROUND(
        COALESCE(SUM(s.quantity * p.unit_cost), 0),
        2
    ) AS estimated_cogs,

    ROUND(
        COALESCE(SUM(s.net_sales), 0) -
        COALESCE(SUM(s.quantity * p.unit_cost), 0),
        2
    ) AS estimated_gross_profit,

    ROUND(
        100.0 * (
            COALESCE(SUM(s.net_sales), 0) -
            COALESCE(SUM(s.quantity * p.unit_cost), 0)
        ) / NULLIF(COALESCE(SUM(s.net_sales), 0), 0),
        2
    ) AS estimated_gross_margin_pct

FROM analytics.products p
LEFT JOIN analytics.vw_completed_sales s
    ON p.product_id = s.product_id

GROUP BY
    p.product_id,
    p.product_name,
    p.category;


CREATE OR REPLACE VIEW analytics.vw_monthly_profitability AS
SELECT
    DATE_TRUNC('month', s.order_date)::DATE AS sales_month,

    COUNT(DISTINCT s.order_id) AS total_orders,
    SUM(s.quantity) AS units_sold,

    ROUND(SUM(s.net_sales), 2) AS net_sales,

    ROUND(
        SUM(s.quantity * p.unit_cost), 2
    ) AS estimated_cogs,

    ROUND(
        SUM(s.net_sales) -
        SUM(s.quantity * p.unit_cost), 2
    ) AS estimated_gross_profit,

    ROUND(
        100.0 * (
            SUM(s.net_sales) -
            SUM(s.quantity * p.unit_cost)
        ) / NULLIF(SUM(s.net_sales), 0),
        2
    ) AS estimated_gross_margin_pct

FROM analytics.vw_completed_sales s
JOIN analytics.products p
    ON s.product_id = p.product_id

GROUP BY DATE_TRUNC('month', s.order_date)::DATE;


CREATE OR REPLACE VIEW analytics.vw_monthly_business_performance AS
SELECT
    DATE_TRUNC('month', s.order_date)::date AS sales_month,

    COUNT(DISTINCT s.order_id) AS total_orders,
    COUNT(DISTINCT s.customer_id) AS total_customers,

    SUM(s.quantity) AS units_sold,

    ROUND(SUM(s.gross_sales), 2) AS gross_sales,
    ROUND(SUM(s.discount_amount), 2) AS total_discounts,
    ROUND(SUM(s.net_sales), 2) AS net_sales,

    ROUND(
        SUM(s.quantity * p.unit_cost), 2
    ) AS estimated_cogs,

    ROUND(
        SUM(s.net_sales) -
        SUM(s.quantity * p.unit_cost), 2
    ) AS estimated_gross_profit,

    ROUND(
        100.0 * (
            SUM(s.net_sales) -
            SUM(s.quantity * p.unit_cost)
        ) / NULLIF(SUM(s.net_sales), 0),
        2
    ) AS estimated_gross_margin_pct

FROM analytics.vw_completed_sales s
JOIN analytics.products p
    ON s.product_id = p.product_id

GROUP BY DATE_TRUNC('month', s.order_date)::date
ORDER BY sales_month;