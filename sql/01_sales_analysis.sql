
-- =========================================================
-- SUPPLYSENSE - SALES PERFORMANCE ANALYSIS
-- =========================================================

-- 1. Overall sales performance
SELECT
    COUNT(*) AS total_order_items,
    COUNT(DISTINCT "Order Id") AS total_orders,
    ROUND(SUM("Sales")::numeric, 2) AS total_sales,
    SUM("Order Item Quantity") AS total_quantity_sold,
    ROUND(AVG("Sales")::numeric, 2) AS average_sales_per_item,
    ROUND(AVG("Order Item Total")::numeric, 2)
        AS average_item_total
FROM supply_chain_data;


-- 2. Monthly sales performance
SELECT
    order_year,
    order_month,
    COUNT(DISTINCT "Order Id") AS total_orders,
    ROUND(SUM("Sales")::numeric, 2) AS monthly_sales,
    SUM("Order Item Quantity") AS quantity_sold
FROM supply_chain_data
GROUP BY order_year, order_month
ORDER BY order_year, order_month;


-- 3. Yearly sales performance
SELECT
    order_year,
    COUNT(DISTINCT "Order Id") AS total_orders,
    ROUND(SUM("Sales")::numeric, 2) AS yearly_sales,
    SUM("Order Item Quantity") AS quantity_sold
FROM supply_chain_data
GROUP BY order_year
ORDER BY order_year;


-- 4. Top 10 highest-selling products
SELECT
    "Product Name",
    SUM("Order Item Quantity") AS quantity_sold,
    ROUND(SUM("Sales")::numeric, 2) AS total_sales
FROM supply_chain_data
GROUP BY "Product Name"
ORDER BY total_sales DESC
LIMIT 10;


-- 5. Average order value
WITH order_totals AS (
    SELECT
        "Order Id",
        SUM("Sales") AS order_value
    FROM supply_chain_data
    GROUP BY "Order Id"
)
SELECT
    COUNT(*) AS total_orders,
    ROUND(AVG(order_value)::numeric, 2) AS average_order_value,
    ROUND(MAX(order_value)::numeric, 2) AS highest_order_value,
    ROUND(MIN(order_value)::numeric, 2) AS lowest_order_value
FROM order_totals;


-- 6. Monthly sales growth percentage
WITH monthly_sales AS (
    SELECT
        DATE_TRUNC(
            'month',
            "order date (DateOrders)"
        ) AS sales_month,
        SUM("Sales") AS total_sales
    FROM supply_chain_data
    GROUP BY sales_month
),
sales_growth AS (
    SELECT
        sales_month,
        total_sales,
        LAG(total_sales) OVER (
            ORDER BY sales_month
        ) AS previous_month_sales
    FROM monthly_sales
)
SELECT
    TO_CHAR(sales_month, 'YYYY-MM') AS sales_month,
    ROUND(total_sales::numeric, 2) AS total_sales,
    ROUND(previous_month_sales::numeric, 2)
        AS previous_month_sales,
    ROUND(
        (
            (total_sales - previous_month_sales)
            / NULLIF(previous_month_sales, 0)
        * 100)::numeric,
        2
    ) AS sales_growth_percentage
FROM sales_growth
ORDER BY sales_month;


-- 7. Sales by order status
SELECT
    "Order Status",
    COUNT(DISTINCT "Order Id") AS total_orders,
    ROUND(SUM("Sales")::numeric, 2) AS total_sales
FROM supply_chain_data
GROUP BY "Order Status"
ORDER BY total_sales DESC;
