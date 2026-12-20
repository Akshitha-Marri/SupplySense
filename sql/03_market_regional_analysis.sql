
-- =========================================================
-- SUPPLYSENSE - MARKET AND REGIONAL PERFORMANCE ANALYSIS
-- =========================================================


-- 1. Overall market performance
SELECT
    "Market",
    COUNT(DISTINCT "Order Id") AS total_orders,
    COUNT(*) AS total_order_items,
    SUM("Order Item Quantity") AS total_quantity_sold,
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue,
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    ) AS total_profit
FROM supply_chain_data
GROUP BY "Market"
ORDER BY total_revenue DESC;


-- 2. Regional sales performance
SELECT
    "Order Region",
    COUNT(DISTINCT "Order Id") AS total_orders,
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue,
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    ) AS total_profit
FROM supply_chain_data
GROUP BY "Order Region"
ORDER BY total_revenue DESC;


-- 3. Country-level sales performance
SELECT
    "Order Country",
    COUNT(DISTINCT "Order Id") AS total_orders,
    SUM("Order Item Quantity") AS total_quantity_sold,
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue
FROM supply_chain_data
GROUP BY "Order Country"
ORDER BY total_revenue DESC
LIMIT 20;


-- 4. Market contribution to total revenue
WITH market_sales AS (
    SELECT
        "Market",
        SUM("Sales") AS total_revenue
    FROM supply_chain_data
    GROUP BY "Market"
)
SELECT
    "Market",
    ROUND(total_revenue::numeric, 2) AS total_revenue,
    ROUND(
        (
            total_revenue / SUM(total_revenue) OVER ()
            * 100
        )::numeric,
        2
    ) AS revenue_contribution_percentage
FROM market_sales
ORDER BY total_revenue DESC;


-- 5. Market ranking by revenue and profit
WITH market_performance AS (
    SELECT
        "Market",
        SUM("Sales") AS total_revenue,
        SUM("Order Profit Per Order") AS total_profit
    FROM supply_chain_data
    GROUP BY "Market"
)
SELECT
    "Market",
    ROUND(total_revenue::numeric, 2) AS total_revenue,
    ROUND(total_profit::numeric, 2) AS total_profit,
    RANK() OVER (
        ORDER BY total_revenue DESC
    ) AS revenue_rank,
    RANK() OVER (
        ORDER BY total_profit DESC
    ) AS profit_rank
FROM market_performance
ORDER BY revenue_rank;


-- 6. Shipping performance by market
SELECT
    "Market",
    COUNT(*) AS total_order_items,
    COUNT(*) FILTER (
        WHERE "Delivery Status" = 'Late delivery'
    ) AS late_order_items,
    COUNT(*) FILTER (
        WHERE "Delivery Status" = 'Shipping canceled'
    ) AS canceled_order_items,
    ROUND(
        (
            COUNT(*) FILTER (
                WHERE "Delivery Status" = 'Late delivery'
            )::numeric
            / NULLIF(
                COUNT(*) FILTER (
                    WHERE "Delivery Status" <> 'Shipping canceled'
                ),
                0
            ) * 100
        ),
        2
    ) AS late_delivery_percentage,
    ROUND(
        AVG("Days for shipping (real)") FILTER (
            WHERE "Delivery Status" <> 'Shipping canceled'
        )::numeric,
        2
    ) AS average_actual_shipping_days
FROM supply_chain_data
GROUP BY "Market"
ORDER BY late_delivery_percentage DESC;


-- 7. Monthly market revenue trends
SELECT
    "Market",
    TO_CHAR(
        DATE_TRUNC(
            'month',
            "order date (DateOrders)"
        ),
        'YYYY-MM'
    ) AS sales_month,
    ROUND(SUM("Sales")::numeric, 2) AS monthly_revenue
FROM supply_chain_data
GROUP BY
    "Market",
    DATE_TRUNC(
        'month',
        "order date (DateOrders)"
    )
ORDER BY
    "Market",
    sales_month;
