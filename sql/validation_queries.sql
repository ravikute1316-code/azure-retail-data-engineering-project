-- Daily sales excluding cancelled orders
SELECT order_date, COUNT(DISTINCT order_id) AS order_count,
       SUM(quantity) AS units_sold, SUM(total_amount) AS gross_sales
FROM dbo.FactSales
WHERE UPPER(order_status) <> 'CANCELLED'
GROUP BY order_date ORDER BY order_date;

-- Sales by category
SELECT p.category, COUNT(DISTINCT s.order_id) AS order_count,
       SUM(s.quantity) AS units_sold, SUM(s.total_amount) AS gross_sales
FROM dbo.FactSales s
JOIN dbo.DimProduct p ON p.product_id = s.product_id
WHERE UPPER(s.order_status) <> 'CANCELLED'
GROUP BY p.category ORDER BY gross_sales DESC;

-- Duplicate orders
SELECT order_id, COUNT(*) AS record_count
FROM dbo.FactSales GROUP BY order_id HAVING COUNT(*) > 1;

-- Amount calculation mismatches
SELECT order_id, quantity, unit_price, total_amount
FROM dbo.FactSales
WHERE ABS(total_amount - quantity * unit_price) > 0.02;

-- Customer lifetime spend
SELECT c.customer_id, c.first_name, c.last_name,
       COUNT(DISTINCT s.order_id) AS order_count, SUM(s.total_amount) AS lifetime_spend
FROM dbo.DimCustomer c JOIN dbo.FactSales s ON s.customer_id = c.customer_id
WHERE UPPER(s.order_status) <> 'CANCELLED'
GROUP BY c.customer_id, c.first_name, c.last_name
ORDER BY lifetime_spend DESC;
