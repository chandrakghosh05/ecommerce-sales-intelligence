-- DataPilot Analytics | E-Commerce Sales Intelligence
-- 01 - Database schema
-- Run first. Creates the analytics schema and core relational tables.
-- Original SQL logic preserved from the consolidated project script.

CREATE SCHEMA IF NOT EXISTS analytics;

CREATE TABLE analytics.customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    customer_name VARCHAR(150) NOT NULL,
    email VARCHAR(255),
    country VARCHAR(100) NOT NULL,
    signup_date DATE NOT NULL
);

CREATE TABLE analytics.products (
    product_id VARCHAR(20) PRIMARY KEY,
    product_name VARCHAR(150) NOT NULL,
    category VARCHAR(100) NOT NULL,
    unit_cost NUMERIC(12,2),
    list_price NUMERIC(12,2),
    description TEXT
);

CREATE TABLE analytics.orders (
    order_id VARCHAR(20) PRIMARY KEY,
    customer_id VARCHAR(20) NOT NULL,
    order_date TIMESTAMP NOT NULL,
    status VARCHAR(30) NOT NULL,
    payment_method VARCHAR(100),

    CONSTRAINT fk_orders_customer
        FOREIGN KEY (customer_id)
        REFERENCES analytics.customers(customer_id)
);

CREATE TABLE analytics.order_items (
    order_item_id VARCHAR(20) PRIMARY KEY,
    order_id VARCHAR(20) NOT NULL,
    product_id VARCHAR(20) NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price NUMERIC(12,2) NOT NULL,
    discount_pct NUMERIC(5,2) NOT NULL,
    order_status VARCHAR(30) NOT NULL,
    gross_sales NUMERIC(14,2) NOT NULL,
    discount_amount NUMERIC(14,4) NOT NULL,
    net_sales NUMERIC(14,4) NOT NULL,

    CONSTRAINT fk_items_order
        FOREIGN KEY (order_id)
        REFERENCES analytics.orders(order_id),

    CONSTRAINT fk_items_product
        FOREIGN KEY (product_id)
        REFERENCES analytics.products(product_id)
);