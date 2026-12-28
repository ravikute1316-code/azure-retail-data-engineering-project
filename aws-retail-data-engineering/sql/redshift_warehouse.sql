-- Optional Amazon Redshift serving layer.
-- Adjust DISTKEY/SORTKEY based on actual data volume and query patterns.

CREATE SCHEMA IF NOT EXISTS retail;

CREATE TABLE IF NOT EXISTS retail.dim_customer (
    customer_id   VARCHAR(64) NOT NULL,
    customer_name VARCHAR(200),
    city          VARCHAR(100),
    state         VARCHAR(100)
)
DISTSTYLE AUTO
SORTKEY(customer_id);

CREATE TABLE IF NOT EXISTS retail.dim_product (
    product_id VARCHAR(64) NOT NULL,
    product_name VARCHAR(200),
    category VARCHAR(100),
    unit_price DECIMAL(12,2)
)
DISTSTYLE AUTO
SORTKEY(product_id);

CREATE TABLE IF NOT EXISTS retail.fact_sales (
    order_id VARCHAR(64) NOT NULL,
    customer_id VARCHAR(64),
    product_id VARCHAR(64),
    order_date DATE,
    quantity INTEGER,
    unit_price DECIMAL(12,2),
    total_amount DECIMAL(14,2)
)
DISTSTYLE AUTO
SORTKEY(order_date);

-- Example analytics query
SELECT order_date, SUM(total_amount) AS daily_revenue,
       COUNT(DISTINCT order_id) AS orders
FROM retail.fact_sales
GROUP BY order_date
ORDER BY order_date;
