
-- =========================================================
-- SUPPLYSENSE - INVENTORY AND PRODUCT RISK ANALYSIS
-- Historical demand and product performance indicators
-- =========================================================


-- 1. Overall product performance
SELECT
    "Product Name",
    COUNT(DISTINCT "Order Id") AS total_orders,
    COUNT(*) AS total_order_items,
    SUM("Order Item Quantity") AS total_quantity_sold,
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue,
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    ) AS total_profit
FROM supply_chain_data
GROUP BY "Product Name"
ORDER BY total_revenue DESC
LIMIT 20;


-- 2. Category-level demand and revenue
SELECT
    "Category Name",
    COUNT(DISTINCT "Order Id") AS total_orders,
    SUM("Order Item Quantity") AS total_quantity_sold,
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue,
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    ) AS total_profit,
    ROUND(
        (
            SUM("Sales")
            / SUM(SUM("Sales")) OVER ()
            * 100
        )::numeric, 2
    ) AS revenue_contribution_percentage
FROM supply_chain_data
GROUP BY "Category Name"
ORDER BY total_revenue DESC;


-- 3. Product demand ranking
WITH product_demand AS (
    SELECT
        "Product Name",
        SUM("Order Item Quantity") AS total_quantity_sold,
        COUNT(DISTINCT "Order Id") AS total_orders,
        SUM("Sales") AS total_revenue
    FROM supply_chain_data
    GROUP BY "Product Name"
)
SELECT
    "Product Name",
    total_quantity_sold,
    total_orders,
    ROUND(total_revenue::numeric, 2) AS total_revenue,
    RANK() OVER (
        ORDER BY total_quantity_sold DESC
    ) AS demand_rank
FROM product_demand
ORDER BY demand_rank
LIMIT 20;


-- 4. Lowest-revenue products
SELECT
    "Product Name",
    COUNT(DISTINCT "Order Id") AS total_orders,
    SUM("Order Item Quantity") AS total_quantity_sold,
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue,
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    ) AS total_profit
FROM supply_chain_data
GROUP BY "Product Name"
ORDER BY total_revenue ASC
LIMIT 20;


-- 5. Product profitability and profit margin
SELECT
    "Product Name",
    ROUND(SUM("Sales")::numeric, 2) AS total_revenue,
    ROUND(
        SUM("Order Profit Per Order")::numeric, 2
    ) AS total_profit,
    ROUND(
        (
            SUM("Order Profit Per Order")
            / NULLIF(SUM("Sales"), 0)
            * 100
        )::numeric, 2
    ) AS profit_margin_percentage,
    COUNT(*) FILTER (
        WHERE "Order Profit Per Order" < 0
    ) AS loss_making_items
FROM supply_chain_data
GROUP BY "Product Name"
ORDER BY profit_margin_percentage ASC
LIMIT 20;


-- 6. Monthly demand trends for the top 10 products
WITH top_products AS (
    SELECT
        "Product Name",
        SUM("Order Item Quantity") AS total_quantity
    FROM supply_chain_data
    GROUP BY "Product Name"
    ORDER BY total_quantity DESC
    LIMIT 10
)
SELECT
    s."Product Name",
    s.order_year,
    s.order_month,
    SUM(s."Order Item Quantity") AS monthly_quantity_sold,
    ROUND(SUM(s."Sales")::numeric, 2) AS monthly_revenue
FROM supply_chain_data AS s
INNER JOIN top_products AS p
    ON s."Product Name" = p."Product Name"
GROUP BY
    s."Product Name",
    s.order_year,
    s.order_month
ORDER BY
    s."Product Name",
    s.order_year,
    s.order_month;


-- 7. Product revenue concentration analysis
WITH product_revenue AS (
    SELECT
        "Product Name",
        SUM("Sales") AS total_revenue
    FROM supply_chain_data
    GROUP BY "Product Name"
),
ranked_products AS (
    SELECT
        "Product Name",
        total_revenue,
        SUM(total_revenue) OVER (
            ORDER BY total_revenue DESC
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ) AS cumulative_revenue,
        SUM(total_revenue) OVER () AS overall_revenue
    FROM product_revenue
)
SELECT
    "Product Name",
    ROUND(total_revenue::numeric, 2) AS total_revenue,
    ROUND(
        (total_revenue / overall_revenue * 100)::numeric,
        2
    ) AS individual_revenue_percentage,
    ROUND(
        (cumulative_revenue / overall_revenue * 100)::numeric,
        2
    ) AS cumulative_revenue_percentage
FROM ranked_products
ORDER BY total_revenue DESC
LIMIT 30;
