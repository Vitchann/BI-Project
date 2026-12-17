USE Olist_DW_Course;
GO
-- Baseline for Excel, SSAS, MDX and Power BI.
-- Money in BRL; price is merchandise value, not platform net revenue.
-- Sales KPIs use delivered orders only.

-- BQ01: merchandise value, distinct orders and units.
SELECT SUM(price) AS merchandise_value,
       COUNT(DISTINCT order_id) AS order_count,
       COUNT_BIG(*) AS item_count
FROM dbo.FactSales WHERE order_status = 'delivered';

-- BQ02: monthly sales and orders.
SELECT d.year_month, SUM(f.price) AS merchandise_value,
       COUNT(DISTINCT f.order_id) AS order_count
FROM dbo.FactSales f JOIN dbo.DimDate d ON f.order_date=d.order_date
WHERE f.order_status='delivered'
GROUP BY d.year_month ORDER BY d.year_month;

-- BQ03: top ten categories by merchandise value.
SELECT TOP (10) p.product_category_name_english AS category,
       SUM(f.price) AS merchandise_value
FROM dbo.FactSales f JOIN dbo.DimProduct p ON f.product_id=p.product_id
WHERE f.order_status='delivered'
GROUP BY p.product_category_name_english
ORDER BY merchandise_value DESC, category;

-- BQ04: sales by customer state.
SELECT c.customer_state, SUM(f.price) AS merchandise_value
FROM dbo.FactSales f JOIN dbo.DimCustomer c ON f.customer_id=c.customer_id
WHERE f.order_status='delivered'
GROUP BY c.customer_state ORDER BY merchandise_value DESC, c.customer_state;

-- BQ05: top ten sellers by merchandise value.
SELECT TOP (10) seller_id, SUM(price) AS merchandise_value
FROM dbo.FactSales WHERE order_status='delivered'
GROUP BY seller_id ORDER BY merchandise_value DESC, seller_id;

-- BQ06: item count by product category.
SELECT p.product_category_name_english AS category, COUNT_BIG(*) AS item_count
FROM dbo.FactSales f JOIN dbo.DimProduct p ON f.product_id=p.product_id
WHERE f.order_status='delivered'
GROUP BY p.product_category_name_english ORDER BY item_count DESC, category;

-- BQ07: average order value by customer state.
SELECT c.customer_state,
       SUM(f.price) AS merchandise_value,
       COUNT(DISTINCT f.order_id) AS order_count,
       CAST(SUM(f.price) / NULLIF(COUNT(DISTINCT f.order_id),0) AS DECIMAL(18,2)) AS avg_order_value
FROM dbo.FactSales f JOIN dbo.DimCustomer c ON f.customer_id=c.customer_id
WHERE f.order_status='delivered'
GROUP BY c.customer_state ORDER BY avg_order_value DESC, c.customer_state;

-- BQ08: freight by customer state.
SELECT c.customer_state, SUM(f.freight_value) AS freight_value,
       CAST(100.0 * SUM(f.freight_value) / NULLIF(SUM(f.price),0) AS DECIMAL(18,2)) AS freight_to_price_pct
FROM dbo.FactSales f JOIN dbo.DimCustomer c ON f.customer_id=c.customer_id
WHERE f.order_status='delivered'
GROUP BY c.customer_state ORDER BY freight_value DESC, c.customer_state;

-- BQ09: monthly late delivery rate (distinct orders).
SELECT d.year_month,
       COUNT(DISTINCT f.order_id) AS eligible_orders,
       COUNT(DISTINCT CASE WHEN f.delivery_outcome='Late' THEN f.order_id END) AS late_orders,
       CAST(100.0 * COUNT(DISTINCT CASE WHEN f.delivery_outcome='Late' THEN f.order_id END)
          / NULLIF(COUNT(DISTINCT f.order_id),0) AS DECIMAL(8,2)) AS late_rate_pct
FROM dbo.FactSales f JOIN dbo.DimDate d ON f.order_date=d.order_date
WHERE f.order_status='delivered' AND f.delivery_outcome IN ('Late','On time')
GROUP BY d.year_month ORDER BY d.year_month;

-- BQ10: late delivery rate by customer state (distinct orders).
SELECT c.customer_state,
       COUNT(DISTINCT f.order_id) AS eligible_orders,
       COUNT(DISTINCT CASE WHEN f.delivery_outcome='Late' THEN f.order_id END) AS late_orders,
       CAST(100.0 * COUNT(DISTINCT CASE WHEN f.delivery_outcome='Late' THEN f.order_id END)
          / NULLIF(COUNT(DISTINCT f.order_id),0) AS DECIMAL(8,2)) AS late_rate_pct
FROM dbo.FactSales f JOIN dbo.DimCustomer c ON f.customer_id=c.customer_id
WHERE f.order_status='delivered' AND f.delivery_outcome IN ('Late','On time')
GROUP BY c.customer_state ORDER BY late_rate_pct DESC, c.customer_state;
