
-- =========================================================
-- SUPPLYSENSE - FINANCIAL AND PROFITABILITY ANALYSIS
-- =========================================================


-- 1. Overall financial performance
SELECT
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue,
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    ) AS total_profit,
    ROUND(
        AVG("Order Profit Per Order")::numeric, 2
    ) AS average_profit_per_item,
    ROUND(
        (
            SUM("Order Profit Per Order")
            / NULLIF(SUM("Sales"), 0) * 100
        )::numeric, 2
    ) AS overall_profit_margin_percentage,
    COUNT(*) FILTER (
        WHERE "Order Profit Per Order" < 0
    ) AS loss_making_items
FROM supply_chain_data;


-- 2. Profitability by product category
SELECT
    "Category Name",
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue,
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    ) AS total_profit,
    ROUND(
        (
            SUM("Order Profit Per Order")
            / NULLIF(SUM("Sales"), 0) * 100
        )::numeric, 2
    ) AS profit_margin_percentage
FROM supply_chain_data
GROUP BY "Category Name"
ORDER BY total_profit DESC;


-- 3. Profitability by market
SELECT
    "Market",
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue,
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    ) AS total_profit,
    ROUND(
        (
            SUM("Order Profit Per Order")
            / NULLIF(SUM("Sales"), 0) * 100
        )::numeric, 2
    ) AS profit_margin_percentage
FROM supply_chain_data
GROUP BY "Market"
ORDER BY total_profit DESC;


-- 4. Profitability by geographical region
SELECT
    "Order Region",
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue,
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    ) AS total_profit,
    ROUND(
        (
            SUM("Order Profit Per Order")
            / NULLIF(SUM("Sales"), 0) * 100
        )::numeric, 2
    ) AS profit_margin_percentage
FROM supply_chain_data
GROUP BY "Order Region"
ORDER BY total_profit DESC;


-- 5. Discount impact on profitability
SELECT
    CASE
        WHEN "Order Item Discount Rate" < 0.05
            THEN 'Below 5%'
        WHEN "Order Item Discount Rate" < 0.10
            THEN '5% - 9.99%'
        WHEN "Order Item Discount Rate" < 0.20
            THEN '10% - 19.99%'
        WHEN "Order Item Discount Rate" < 0.30
            THEN '20% - 29.99%'
        ELSE '30% and above'
    END AS discount_range,
    COUNT(*) AS total_order_items,
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue,
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    ) AS total_profit,
    ROUND(
        AVG("Order Profit Per Order")::numeric, 2
    ) AS average_profit_per_item
FROM supply_chain_data
GROUP BY discount_range
ORDER BY MIN("Order Item Discount Rate");


-- 6. Monthly financial performance
SELECT
    order_year,
    order_month,
    ROUND(SUM("Sales")::numeric, 2) AS monthly_revenue,
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    ) AS monthly_profit,
    ROUND(
        (
            SUM("Order Profit Per Order")
            / NULLIF(SUM("Sales"), 0) * 100
        )::numeric, 2
    ) AS monthly_profit_margin_percentage
FROM supply_chain_data
GROUP BY order_year, order_month
ORDER BY order_year, order_month;


-- 7. Profitable versus loss-making orders
WITH order_financials AS (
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
    END AS financial_category,
    COUNT(*) AS total_orders,
    ROUND(SUM(order_revenue)::numeric, 2) AS total_revenue,
    ROUND(SUM(order_profit)::numeric, 2) AS total_profit,
    ROUND(
        AVG(order_profit)::numeric, 2
    ) AS average_profit_per_order
FROM order_financials
GROUP BY financial_category
ORDER BY total_profit DESC;
