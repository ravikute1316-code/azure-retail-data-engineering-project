-- Replace retail_analytics with your Glue Data Catalog database.
-- Register curated Parquet prefixes as tables using a Glue crawler or DDL.

-- 1. Daily revenue and order trends
SELECT order_date,
       COUNT(DISTINCT order_id) AS order_count,
       SUM(quantity) AS units_sold,
       ROUND(SUM(total_amount), 2) AS revenue
FROM retail_analytics.sales
GROUP BY order_date
ORDER BY order_date;

-- 2. Revenue by product category
SELECT p.category,
       COUNT(DISTINCT s.order_id) AS order_count,
       SUM(s.quantity) AS units_sold,
       ROUND(SUM(s.total_amount), 2) AS revenue
FROM retail_analytics.sales s
JOIN retail_analytics.products p
  ON s.product_id = p.product_id
GROUP BY p.category
ORDER BY revenue DESC;

-- 3. Top 10 customers by lifetime spend
SELECT c.customer_id, c.customer_name,
       ROUND(SUM(s.total_amount), 2) AS lifetime_spend
FROM retail_analytics.sales s
JOIN retail_analytics.customers c
  ON s.customer_id = c.customer_id
GROUP BY c.customer_id, c.customer_name
ORDER BY lifetime_spend DESC
LIMIT 10;

-- 4. Basic quality checks
SELECT COUNT(*) AS null_order_ids
FROM retail_analytics.sales
WHERE order_id IS NULL OR TRIM(order_id) = '';

SELECT COUNT(*) AS invalid_sales_amounts
FROM retail_analytics.sales
WHERE quantity <= 0
   OR unit_price <= 0
   OR ABS(total_amount - (quantity * unit_price)) > 0.01;

-- 5. Duplicate order IDs (expected result: zero)
SELECT order_id, COUNT(*) AS row_count
FROM retail_analytics.sales
GROUP BY order_id
HAVING COUNT(*) > 1;
