
-- =========================================================
-- SUPPLYSENSE - DELIVERY AND LOGISTICS PERFORMANCE ANALYSIS
-- =========================================================


-- 1. Overall delivery performance
SELECT
    "Delivery Status",
    COUNT(*) AS total_order_items,
    COUNT(DISTINCT "Order Id") AS total_orders,
    ROUND(
        AVG("Days for shipping (real)")::numeric, 2
    ) AS average_actual_shipping_days,
    ROUND(
        AVG("Days for shipment (scheduled)")::numeric, 2
    ) AS average_scheduled_shipping_days
FROM supply_chain_data
GROUP BY "Delivery Status"
ORDER BY total_order_items DESC;


-- 2. Shipping mode performance
SELECT
    "Shipping Mode",
    COUNT(*) AS total_order_items,
    COUNT(DISTINCT "Order Id") AS total_orders,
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
GROUP BY "Shipping Mode"
ORDER BY late_delivery_percentage DESC;


-- 3. Actual versus scheduled shipping time
SELECT
    "Shipping Mode",
    ROUND(
        AVG("Days for shipping (real)")::numeric, 2
    ) AS average_actual_days,
    ROUND(
        AVG("Days for shipment (scheduled)")::numeric, 2
    ) AS average_scheduled_days,
    ROUND(
        AVG(
            "Days for shipping (real)"
            - "Days for shipment (scheduled)"
        )::numeric, 2
    ) AS average_delay_days
FROM supply_chain_data
WHERE "Delivery Status" <> 'Shipping canceled'
GROUP BY "Shipping Mode"
ORDER BY average_delay_days DESC;


-- 4. Delivery risk analysis
SELECT
    "Late_delivery_risk",
    COUNT(*) AS total_order_items,
    COUNT(DISTINCT "Order Id") AS total_orders,
    COUNT(*) FILTER (
        WHERE "Delivery Status" = 'Late delivery'
    ) AS late_order_items,
    ROUND(
        (
            COUNT(*) FILTER (
                WHERE "Delivery Status" = 'Late delivery'
            )::numeric
            / NULLIF(COUNT(*), 0) * 100
        ),
        2
    ) AS late_delivery_percentage
FROM supply_chain_data
GROUP BY "Late_delivery_risk"
ORDER BY "Late_delivery_risk";


-- 5. Regional delivery performance
SELECT
    "Order Region",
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
GROUP BY "Order Region"
ORDER BY late_delivery_percentage DESC;


-- 6. Monthly delivery performance
SELECT
    order_year,
    order_month,
    COUNT(*) FILTER (
        WHERE "Delivery Status" <> 'Shipping canceled'
    ) AS eligible_order_items,
    COUNT(*) FILTER (
        WHERE "Delivery Status" = 'Late delivery'
    ) AS late_order_items,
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
    ) AS late_delivery_percentage
FROM supply_chain_data
GROUP BY order_year, order_month
ORDER BY order_year, order_month;


-- 7. Delivery delay distribution
SELECT
    delivery_delay_days,
    COUNT(*) AS total_order_items,
    COUNT(DISTINCT "Order Id") AS total_orders
FROM supply_chain_data
WHERE "Delivery Status" <> 'Shipping canceled'
GROUP BY delivery_delay_days
ORDER BY delivery_delay_days;
