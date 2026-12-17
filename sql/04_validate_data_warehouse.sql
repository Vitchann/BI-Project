USE Olist_DW_Course;
GO

-- Execute AFTER the SSIS dimension and fact flows.
-- Expected counts match olist.xlsx, full data.
WITH counts AS (
    SELECT 'DimCustomer' AS table_name, COUNT_BIG(*) AS actual_rows, 98666 AS expected_rows FROM dbo.DimCustomer
    UNION ALL SELECT 'DimProduct', COUNT_BIG(*), 32951 FROM dbo.DimProduct
    UNION ALL SELECT 'DimSeller', COUNT_BIG(*), 3095 FROM dbo.DimSeller
    UNION ALL SELECT 'DimDate', COUNT_BIG(*), 616 FROM dbo.DimDate
    UNION ALL SELECT 'DimOrderStatus', COUNT_BIG(*), 7 FROM dbo.DimOrderStatus
    UNION ALL SELECT 'FactSales', COUNT_BIG(*), 112650 FROM dbo.FactSales
)
SELECT table_name, actual_rows, expected_rows,
       CASE WHEN actual_rows = expected_rows THEN 'PASS' ELSE 'FAIL' END AS result
FROM counts;

-- Expect no rows. The primary key also prevents duplicates.
SELECT order_id, order_item_id, COUNT(*) AS duplicate_count
FROM dbo.FactSales
GROUP BY order_id, order_item_id
HAVING COUNT(*) > 1;

-- Expect zero orphan rows for each dimension.
SELECT
    SUM(CASE WHEN c.customer_id IS NULL THEN 1 ELSE 0 END) AS orphan_customer,
    SUM(CASE WHEN p.product_id IS NULL THEN 1 ELSE 0 END) AS orphan_product,
    SUM(CASE WHEN s.seller_id IS NULL THEN 1 ELSE 0 END) AS orphan_seller,
    SUM(CASE WHEN d.order_date IS NULL THEN 1 ELSE 0 END) AS orphan_date,
    SUM(CASE WHEN os.order_status IS NULL THEN 1 ELSE 0 END) AS orphan_status
FROM dbo.FactSales f
LEFT JOIN dbo.DimCustomer c ON f.customer_id = c.customer_id
LEFT JOIN dbo.DimProduct p ON f.product_id = p.product_id
LEFT JOIN dbo.DimSeller s ON f.seller_id = s.seller_id
LEFT JOIN dbo.DimDate d ON f.order_date = d.order_date
LEFT JOIN dbo.DimOrderStatus os ON f.order_status = os.order_status;

-- Expect 98,666 distinct orders; 13,591,643.70 price; 2,251,909.54 freight.
SELECT COUNT_BIG(*) AS item_rows,
       COUNT(DISTINCT order_id) AS distinct_orders,
       SUM(price) AS merchandise_value,
       SUM(freight_value) AS freight_value,
       MIN(order_date) AS first_order_date,
       MAX(order_date) AS last_order_date
FROM dbo.FactSales;

-- Expect 110,197 delivered items; 96,478 delivered orders;
-- price 13,221,498.11; freight 2,198,275.64.
SELECT COUNT_BIG(*) AS delivered_items,
       COUNT(DISTINCT order_id) AS delivered_orders,
       SUM(price) AS merchandise_value,
       SUM(freight_value) AS freight_value
FROM dbo.FactSales
WHERE order_status = 'delivered';

-- Expect 96,470 eligible orders, 6,534 late orders and approximately 6.77%.
SELECT COUNT(DISTINCT CASE WHEN delivery_outcome IN ('Late','On time') THEN order_id END) AS eligible_orders,
       COUNT(DISTINCT CASE WHEN delivery_outcome = 'Late' THEN order_id END) AS late_orders,
       CAST(100.0 * COUNT(DISTINCT CASE WHEN delivery_outcome = 'Late' THEN order_id END)
            / NULLIF(COUNT(DISTINCT CASE WHEN delivery_outcome IN ('Late','On time') THEN order_id END),0)
            AS DECIMAL(8,2)) AS late_rate_pct
FROM dbo.FactSales
WHERE order_status = 'delivered';

-- Expect 0. Detect incorrect Excel dates or date attributes.
SELECT COUNT(*) AS wrong_order_date
FROM dbo.FactSales
WHERE order_date <> CAST(order_purchase_timestamp AS DATE);

SELECT COUNT(*) AS wrong_date_attributes
FROM dbo.DimDate
WHERE [year] <> YEAR(order_date)
   OR [month] <> MONTH(order_date)
   OR year_month <> CONVERT(CHAR(7),order_date,120);

-- Expect 0. Validate signed delay and outcome exactly as defined in Excel.
SELECT COUNT(*) AS wrong_delay_or_outcome
FROM dbo.FactSales
WHERE
    (order_status = 'delivered' AND order_delivered_customer_date IS NOT NULL
        AND (delay_days IS NULL OR delay_days <>
            DATEDIFF(DAY, CAST(order_estimated_delivery_date AS DATE),
                          CAST(order_delivered_customer_date AS DATE))
            OR delivery_outcome <>
                CASE WHEN DATEDIFF(DAY, CAST(order_estimated_delivery_date AS DATE),
                                        CAST(order_delivered_customer_date AS DATE)) > 0
                     THEN 'Late' ELSE 'On time' END))
 OR ((order_status <> 'delivered' OR order_delivered_customer_date IS NULL)
        AND (delay_days IS NOT NULL OR delivery_outcome <> 'Not eligible'));
