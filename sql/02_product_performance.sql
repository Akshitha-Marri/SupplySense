
-- =========================================================
-- SUPPLYSENSE - PRODUCT PERFORMANCE ANALYSIS
-- =========================================================


-- 1. Product-wise sales and quantity performance
SELECT
    "Product Name",
    "Category Name",
    SUM("Order Item Quantity") AS total_quantity_sold,
    COUNT(*) AS total_order_items,
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue,
    ROUND(AVG("Sales")::numeric, 2) AS average_item_sales
FROM supply_chain_data
GROUP BY
    "Product Name",
    "Category Name"
ORDER BY total_revenue DESC
LIMIT 20;


-- 2. Category-wise performance
SELECT
    "Category Name",
    COUNT(DISTINCT "Product Name") AS total_products,
    SUM("Order Item Quantity") AS total_quantity_sold,
    COUNT(*) AS total_order_items,
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue,
    ROUND(SUM("Order Profit Per Order")::numeric, 2)
        AS total_profit
FROM supply_chain_data
GROUP BY "Category Name"
ORDER BY total_revenue DESC;


-- 3. Department-wise performance
SELECT
    "Department Name",
    COUNT(DISTINCT "Product Name") AS total_products,
    SUM("Order Item Quantity") AS total_quantity_sold,
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue,
    ROUND(SUM("Order Profit Per Order")::numeric, 2)
        AS total_profit
FROM supply_chain_data
GROUP BY "Department Name"
ORDER BY total_revenue DESC;


-- 4. Product contribution to total revenue
WITH product_sales AS (
    SELECT
        "Product Name",
        SUM("Sales") AS total_revenue
    FROM supply_chain_data
    GROUP BY "Product Name"
)
SELECT
    "Product Name",
    ROUND(total_revenue::numeric, 2) AS total_revenue,
    ROUND(
        (
            total_revenue
            / SUM(total_revenue) OVER ()
        * 100)::numeric,
        2
    ) AS revenue_contribution_percentage
FROM product_sales
ORDER BY total_revenue DESC
LIMIT 20;


-- 5. Product ranking within each category
WITH product_performance AS (
    SELECT
        "Category Name",
        "Product Name",
        SUM("Sales") AS total_revenue
    FROM supply_chain_data
    GROUP BY
        "Category Name",
        "Product Name"
)
SELECT
    "Category Name",
    "Product Name",
    ROUND(total_revenue::numeric, 2) AS total_revenue,
    RANK() OVER (
        PARTITION BY "Category Name"
        ORDER BY total_revenue DESC
    ) AS category_product_rank
FROM product_performance
ORDER BY
    "Category Name",
    category_product_rank;


-- 6. Running total of monthly sales
WITH monthly_sales AS (
    SELECT
        DATE_TRUNC(
            'month',
            "order date (DateOrders)"
        ) AS sales_month,
        SUM("Sales") AS total_sales
    FROM supply_chain_data
    GROUP BY sales_month
)
SELECT
    TO_CHAR(sales_month, 'YYYY-MM') AS sales_month,
    ROUND(total_sales::numeric, 2) AS monthly_sales,
    ROUND(
        SUM(total_sales) OVER (
            ORDER BY sales_month
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        )::numeric,
        2
    ) AS cumulative_sales
FROM monthly_sales
ORDER BY sales_month;


-- 7. Most profitable products
SELECT
    "Product Name",
    "Category Name",
    ROUND(
        SUM("Order Profit Per Order")::numeric,
        2
    ) AS total_profit,
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue,
    ROUND(
        (
            SUM("Order Profit Per Order")
            / NULLIF(SUM("Sales"), 0)
            * 100
        )::numeric,
        2
    ) AS profit_margin_percentage
FROM supply_chain_data
GROUP BY
    "Product Name",
    "Category Name"
ORDER BY total_profit DESC
LIMIT 20;
