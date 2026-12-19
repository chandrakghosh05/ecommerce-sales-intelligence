-- DataPilot Analytics | E-Commerce Sales Intelligence
-- 04 - Business analysis queries
-- Run after 02_views.sql.
-- Includes category sales, customer repeat behavior, product rankings,
-- Pareto contribution, monthly trends and cohort analysis.

SELECT
    category,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(quantity) AS units_sold,
    ROUND(SUM(net_sales), 2) AS net_sales
FROM analytics.vw_completed_sales
GROUP BY category
ORDER BY net_sales DESC;


SELECT
    COUNT(*) AS total_customers,

    COUNT(*) FILTER (
        WHERE completed_orders >= 2
    ) AS repeat_customers,

    COUNT(*) FILTER (
        WHERE completed_orders = 1
    ) AS one_time_customers,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE completed_orders >= 2
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS repeat_customer_rate,

    ROUND(
        AVG(completed_orders),
        2
    ) AS average_orders_per_customer

FROM analytics.vw_customer_performance;


SELECT *
FROM analytics.vw_product_performance
WHERE units_sold > 0
ORDER BY net_sales DESC
LIMIT 10;

SELECT *
FROM analytics.vw_product_performance
WHERE units_sold > 0
ORDER BY net_sales ASC
LIMIT 10;

WITH ranked_products AS (
    SELECT
        product_id,
        product_name,
        category,
        net_sales,
        SUM(net_sales) OVER (
            ORDER BY net_sales DESC
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ) AS cumulative_revenue
    FROM analytics.vw_product_performance
    WHERE units_sold > 0
)
SELECT
    product_id,
    product_name,
    category,
    ROUND(net_sales, 2) AS net_sales,
    ROUND(
        100.0 * net_sales /
        NULLIF(SUM(net_sales) OVER (), 0),
        2
    ) AS revenue_share_pct,
    ROUND(
        100.0 * cumulative_revenue /
        NULLIF(SUM(net_sales) OVER (), 0),
        2
    ) AS cumulative_revenue_pct
FROM ranked_products
ORDER BY net_sales DESC;


WITH monthly_comparison AS (
    SELECT
        *,
        LAG(net_sales) OVER (
            ORDER BY sales_month
        ) AS previous_month_sales
    FROM analytics.vw_monthly_sales
)
SELECT
    sales_month,
    total_orders,
    unique_customers,
    units_sold,
    net_sales,
    previous_month_sales,
    ROUND(
        100.0 * (net_sales - previous_month_sales) /
        NULLIF(previous_month_sales, 0),
        2
    ) AS mom_growth_pct
FROM monthly_comparison
ORDER BY sales_month;

WITH first_purchase AS (
    SELECT
        customer_id,
        DATE_TRUNC('month', MIN(order_date))::DATE
            AS cohort_month
    FROM analytics.vw_completed_sales
    GROUP BY customer_id
),

customer_activity AS (
    SELECT DISTINCT
        customer_id,
        DATE_TRUNC('month', order_date)::DATE
            AS activity_month
    FROM analytics.vw_completed_sales
),

cohort_activity AS (
    SELECT
        fp.customer_id,
        fp.cohort_month,
        ca.activity_month,

        (
            EXTRACT(YEAR FROM ca.activity_month) -
            EXTRACT(YEAR FROM fp.cohort_month)
        ) * 12
        +
        (
            EXTRACT(MONTH FROM ca.activity_month) -
            EXTRACT(MONTH FROM fp.cohort_month)
        ) AS cohort_index

    FROM first_purchase fp
    JOIN customer_activity ca
        ON fp.customer_id = ca.customer_id
),

cohort_sizes AS (
    SELECT
        cohort_month,
        COUNT(*) AS cohort_size
    FROM first_purchase
    GROUP BY cohort_month
),

retention AS (
    SELECT
        cohort_month,
        cohort_index,
        COUNT(DISTINCT customer_id) AS active_customers
    FROM cohort_activity
    GROUP BY cohort_month, cohort_index
)

SELECT
    r.cohort_month,
    cs.cohort_size,
    r.cohort_index,
    r.active_customers,

    ROUND(
        100.0 * r.active_customers /
        NULLIF(cs.cohort_size, 0),
        2
    ) AS retention_rate_pct

FROM retention r
JOIN cohort_sizes cs
    ON r.cohort_month = cs.cohort_month

ORDER BY
    r.cohort_month,
    r.cohort_index;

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
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(estimated_cogs), 2) AS estimated_cogs,
    ROUND(SUM(estimated_gross_profit), 2)
        AS estimated_gross_profit,

    ROUND(
        100.0 * SUM(estimated_gross_profit) /
        NULLIF(SUM(net_sales), 0),
        2
    ) AS estimated_gross_margin_pct

FROM analytics.vw_product_economics;

SELECT
    category,
    COUNT(*) AS products,
    SUM(units_sold) AS units_sold,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(estimated_cogs), 2) AS estimated_cogs,
    ROUND(SUM(estimated_gross_profit), 2)
        AS estimated_gross_profit,

    ROUND(
        100.0 * SUM(estimated_gross_profit) /
        NULLIF(SUM(net_sales), 0),
        2
    ) AS estimated_gross_margin_pct

FROM analytics.vw_product_economics
GROUP BY category
ORDER BY estimated_gross_profit DESC;

SELECT
    product_id,
    product_name,
    category,
    units_sold,
    net_sales,
    estimated_cogs,
    estimated_gross_profit,
    estimated_gross_margin_pct
FROM analytics.vw_product_economics
ORDER BY estimated_gross_profit DESC
LIMIT 10;

SELECT
    product_id,
    product_name,
    category,
    units_sold,
    net_sales,
    estimated_cogs,
    estimated_gross_profit,
    estimated_gross_margin_pct
FROM analytics.vw_product_economics
ORDER BY estimated_gross_profit ASC
LIMIT 10;


SELECT *
FROM analytics.vw_monthly_profitability
ORDER BY sales_month;


SELECT *
FROM analytics.vw_monthly_business_performance
ORDER BY sales_month;