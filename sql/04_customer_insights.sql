
-- =========================================================
-- SUPPLYSENSE - CUSTOMER PURCHASING INSIGHTS
-- Privacy-safe order-level behavioral analysis
-- =========================================================


-- 1. Overall purchasing behavior
WITH order_summary AS (
    SELECT
        "Order Id",
        SUM("Sales") AS order_value
    FROM supply_chain_data
    GROUP BY "Order Id"
)
SELECT
    COUNT(*) AS total_orders,
    (SELECT COUNT(*) FROM supply_chain_data) AS total_order_items,
    ROUND(SUM(order_value)::numeric, 2) AS total_revenue,
    ROUND(AVG(order_value)::numeric, 2) AS average_order_value,
    ROUND(MAX(order_value)::numeric, 2) AS highest_order_value
FROM order_summary;


-- 2. Order value distribution
WITH order_values AS (
    SELECT
        "Order Id",
        SUM("Sales") AS order_value
    FROM supply_chain_data
    GROUP BY "Order Id"
)
SELECT
    CASE
        WHEN order_value < 100 THEN 'Below $100'
        WHEN order_value < 250 THEN '$100 - $249'
        WHEN order_value < 500 THEN '$250 - $499'
        WHEN order_value < 1000 THEN '$500 - $999'
        ELSE '$1000 and above'
    END AS order_value_range,
    COUNT(*) AS total_orders,
    ROUND(SUM(order_value)::numeric, 2) AS total_revenue
FROM order_values
GROUP BY order_value_range
ORDER BY MIN(order_value);


-- 3. Purchasing behavior by product category
SELECT
    "Category Name",
    COUNT(DISTINCT "Order Id") AS total_orders,
    COUNT(*) AS total_order_items,
    SUM("Order Item Quantity") AS total_quantity,
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue,
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    ) AS total_profit
FROM supply_chain_data
GROUP BY "Category Name"
ORDER BY total_revenue DESC;


-- 4. Order value by geographical market
WITH order_values AS (
    SELECT
        "Order Id",
        "Market",
        SUM("Sales") AS order_value
    FROM supply_chain_data
    GROUP BY "Order Id", "Market"
)
SELECT
    "Market",
    COUNT(*) AS total_orders,
    ROUND(AVG(order_value)::numeric, 2) AS average_order_value,
    ROUND(SUM(order_value)::numeric, 2) AS total_revenue
FROM order_values
GROUP BY "Market"
ORDER BY total_revenue DESC;


-- 5. Monthly purchasing trends
SELECT
    order_year,
    order_month,
    COUNT(DISTINCT "Order Id") AS total_orders,
    COUNT(*) AS total_order_items,
    ROUND(SUM("Sales")::numeric, 2) AS monthly_revenue,
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    ) AS monthly_profit
FROM supply_chain_data
GROUP BY order_year, order_month
ORDER BY order_year, order_month;


-- 6. Order profitability analysis
WITH order_profitability AS (
    SELECT
        "Order Id",
        SUM("Sales") AS order_revenue,
        SUM("Order Profit Per Order") AS order_profit
    FROM supply_chain_data
    GROUP BY "Order Id"
)
SELECT
    CASE
        WHEN order_profit < 0 THEN 'Loss-making orders'
        WHEN order_profit = 0 THEN 'Break-even orders'
        ELSE 'Profitable orders'
    END AS profitability_category,
    COUNT(*) AS total_orders,
    ROUND(SUM(order_revenue)::numeric, 2) AS total_revenue,
    ROUND(SUM(order_profit)::numeric, 2) AS total_profit
FROM order_profitability
GROUP BY profitability_category
ORDER BY total_orders DESC;


-- 7. Purchasing and delivery behavior
SELECT
    "Order Status",
    "Delivery Status",
    COUNT(DISTINCT "Order Id") AS total_orders,
    COUNT(*) AS total_order_items,
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue,
    ROUND(
        AVG("Days for shipping (real)")::numeric, 2
    ) AS average_actual_shipping_days
FROM supply_chain_data
GROUP BY "Order Status", "Delivery Status"
ORDER BY total_orders DESC;
