CREATE TABLE dbo.DimCustomer (
    customer_id INT NOT NULL PRIMARY KEY,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    email VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(100),
    zip_code VARCHAR(20),
    created_date DATE
);

CREATE TABLE dbo.DimProduct (
    product_id INT NOT NULL PRIMARY KEY,
    product_name VARCHAR(200),
    category VARCHAR(100),
    unit_price DECIMAL(18,2),
    product_status VARCHAR(30)
);

CREATE TABLE dbo.FactSales (
    order_id INT NOT NULL PRIMARY KEY,
    customer_id INT NOT NULL,
    product_id INT NOT NULL,
    order_date DATE,
    quantity INT,
    unit_price DECIMAL(18,2),
    total_amount DECIMAL(18,2),
    order_status VARCHAR(30),
    order_number VARCHAR(30)
);
