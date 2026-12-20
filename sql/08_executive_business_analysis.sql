
-- ============================================================
-- SUPPLYSENSE
-- MODULE 08: EXECUTIVE BUSINESS INTELLIGENCE
-- ============================================================


-- 1. Executive business performance dashboard
SELECT
    COUNT(DISTINCT "Order Id") AS total_orders,
    COUNT(*) AS total_order_items,
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue,
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    ) AS total_profit,
    ROUND(
        (
            SUM("Order Profit Per Order")
            / NULLIF(SUM("Sales"), 0) * 100
        )::numeric, 2
    ) AS profit_margin_percentage,
    ROUND(AVG("Sales")::numeric, 2) AS average_item_sales,
    COUNT(*) FILTER (
        WHERE "Delivery Status" = 'Late delivery'
    ) AS late_delivery_items,
    ROUND(
        (
            COUNT(*) FILTER (
                WHERE "Delivery Status" = 'Late delivery'
            )::numeric
            / NULLIF(
                COUNT(*) FILTER (
                    WHERE "Delivery Status" <> 'Shipping canceled'
                ), 0
            ) * 100
        ), 2
    ) AS late_delivery_percentage
FROM supply_chain_data;


-- 2. Top five markets by revenue and profitability
SELECT
    "Market",
    COUNT(DISTINCT "Order Id") AS total_orders,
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
ORDER BY total_revenue DESC
LIMIT 5;


-- 3. Top ten products by combined business performance
SELECT
    "Product Name",
    COUNT(DISTINCT "Order Id") AS total_orders,
    SUM("Order Item Quantity") AS units_sold,
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue,
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    ) AS total_profit
FROM supply_chain_data
GROUP BY "Product Name"
ORDER BY total_revenue DESC
LIMIT 10;


-- 4. High-revenue but low-margin product categories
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
HAVING SUM("Sales") > 1000000
ORDER BY profit_margin_percentage ASC;


-- 5. Delivery performance by shipping mode
SELECT
    "Shipping Mode",
    COUNT(*) AS total_order_items,
    COUNT(*) FILTER (
        WHERE "Delivery Status" = 'Late delivery'
    ) AS late_delivery_items,
    ROUND(
        (
            COUNT(*) FILTER (
                WHERE "Delivery Status" = 'Late delivery'
            )::numeric
            / NULLIF(
                COUNT(*) FILTER (
                    WHERE "Delivery Status" <> 'Shipping canceled'
                ), 0
            ) * 100
        ), 2
    ) AS late_delivery_percentage,
    ROUND(
        AVG("Days for shipping (real)") FILTER (
            WHERE "Delivery Status" <> 'Shipping canceled'
        )::numeric, 2
    ) AS average_actual_shipping_days
FROM supply_chain_data
GROUP BY "Shipping Mode"
ORDER BY late_delivery_percentage DESC;


-- 6. Monthly revenue and profit growth
WITH monthly_performance AS (
    SELECT
        order_year,
        order_month,
        SUM("Sales") AS monthly_revenue,
        SUM("Order Profit Per Order") AS monthly_profit
    FROM supply_chain_data
    GROUP BY order_year, order_month
),
growth_analysis AS (
    SELECT
        order_year,
        order_month,
        monthly_revenue,
        monthly_profit,
        LAG(monthly_revenue) OVER (
            ORDER BY order_year, order_month
        ) AS previous_month_revenue,
        LAG(monthly_profit) OVER (
            ORDER BY order_year, order_month
        ) AS previous_month_profit
    FROM monthly_performance
)
SELECT
    order_year,
    order_month,
    ROUND(monthly_revenue::numeric, 2) AS monthly_revenue,
    ROUND(monthly_profit::numeric, 2) AS monthly_profit,
    ROUND(
        (
            (monthly_revenue - previous_month_revenue)
            / NULLIF(previous_month_revenue, 0) * 100
        )::numeric, 2
    ) AS revenue_growth_percentage,
    ROUND(
        (
            (monthly_profit - previous_month_profit)
            / NULLIF(ABS(previous_month_profit), 0) * 100
        )::numeric, 2
    ) AS profit_growth_percentage
FROM growth_analysis
ORDER BY order_year, order_month;


-- 7. Executive risk identification
SELECT
    'Loss-making items' AS risk_category,
    COUNT(*) AS affected_items,
    ROUND(
        SUM("Sales")::numeric, 2
    ) AS associated_revenue,
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    ) AS associated_profit
FROM supply_chain_data
WHERE "Order Profit Per Order" < 0

UNION ALL

SELECT
    'Late delivery items',
    COUNT(*),
    ROUND(SUM("Sales")::numeric, 2),
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    )
FROM supply_chain_data
WHERE "Delivery Status" = 'Late delivery'

UNION ALL

SELECT
    'High discount items (20% or above)',
    COUNT(*),
    ROUND(SUM("Sales")::numeric, 2),
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    )
FROM supply_chain_data
WHERE "Order Item Discount Rate" >= 0.20

ORDER BY affected_items DESC;


-- 8. Strategic market opportunity analysis
SELECT
    "Market",
    ROUND(
        SUM("Sales")::numeric, 2
    ) AS total_revenue,
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    ) AS total_profit,
    ROUND(
        (
            SUM("Order Profit Per Order")
            / NULLIF(SUM("Sales"), 0) * 100
        )::numeric, 2
    ) AS profit_margin_percentage,
    COUNT(DISTINCT "Order Id") AS total_orders,
    ROUND(
        (
            COUNT(*) FILTER (
                WHERE "Delivery Status" = 'Late delivery'
            )::numeric
            / NULLIF(
                COUNT(*) FILTER (
                    WHERE "Delivery Status" <> 'Shipping canceled'
                ), 0
            ) * 100
        ), 2
    ) AS late_delivery_percentage
FROM supply_chain_data
GROUP BY "Market"
ORDER BY total_profit DESC;


-- ============================================================
-- END OF MODULE 08
-- ============================================================
