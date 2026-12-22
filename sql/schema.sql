-- ==========================================
-- Project: Zepto Retail Analytics
-- Database Schema
-- ==========================================

CREATE DATABASE IF NOT EXISTS zepto_retail_analytics;

USE zepto_retail_analytics;


-- 1. Customers Table

CREATE TABLE customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    customer_name VARCHAR(100),
    city VARCHAR(50),
    signup_date DATE,
    customer_segment VARCHAR(50),
    first_order_date DATETIME
);


-- 2. Products Table

CREATE TABLE products (
    product_id VARCHAR(20) PRIMARY KEY,
    product_name VARCHAR(100),
    category VARCHAR(100),
    brand VARCHAR(100),
    mrp DECIMAL(12,2),
    buying_price DECIMAL(18,8)
);


-- 3. Stores Table

CREATE TABLE stores (
    store_id VARCHAR(20) PRIMARY KEY,
    store_name VARCHAR(100),
    city VARCHAR(50),
    opening_year INT,
    employee_count INT
);


-- 4. Promotions Table

CREATE TABLE promotions (
    promotion_id VARCHAR(20) PRIMARY KEY,
    promotion_type VARCHAR(50),
    discount_percent DECIMAL(5,2)
);


-- 5. Payments Table

CREATE TABLE payments (
    payment_id VARCHAR(20) PRIMARY KEY,
    payment_method VARCHAR(50)
);


-- 6. Sales Table

CREATE TABLE sales (
    order_id VARCHAR(20) PRIMARY KEY,
    order_date_time DATETIME NOT NULL,
    customer_id VARCHAR(20) NOT NULL,
    product_id VARCHAR(20) NOT NULL,
    store_id VARCHAR(20) NOT NULL,
    payment_id VARCHAR(20) NOT NULL,
    promotion_id VARCHAR(20) NOT NULL,
    quantity INT,
    unit_price DECIMAL(12,2),
    gross_amount DECIMAL(18,8),
    discount_amount DECIMAL(18,8),
    net_amount DECIMAL(18,8),
    delivery_minutes INT,
    order_status ENUM('Delivered', 'Cancelled', 'Returned'),
    operation_charges DECIMAL(18,8),
    order_profit DECIMAL(18,8),
    financial_anomaly_flag TINYINT,
    discount_percentage DECIMAL(10,2),

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id),

    FOREIGN KEY (product_id)
        REFERENCES products(product_id),

    FOREIGN KEY (store_id)
        REFERENCES stores(store_id),

    FOREIGN KEY (payment_id)
        REFERENCES payments(payment_id),

    FOREIGN KEY (promotion_id)
        REFERENCES promotions(promotion_id)
);


-- 7. Indexes for Query Optimization

CREATE INDEX idx_order_date
ON sales(order_date_time);

CREATE INDEX idx_order_status
ON sales(order_status);