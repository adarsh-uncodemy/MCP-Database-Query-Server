CREATE DATABASE IF NOT EXISTS company_analytics;
USE company_analytics;
DROP TABLE IF EXISTS order_items; DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products; DROP TABLE IF EXISTS customers;
CREATE TABLE customers (
  customer_id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(100) NOT NULL, email VARCHAR(150) NOT NULL UNIQUE,
  city VARCHAR(80), created_at DATE NOT NULL, INDEX idx_customers_city (city));
CREATE TABLE products (
  product_id INT AUTO_INCREMENT PRIMARY KEY,
  product_name VARCHAR(120) NOT NULL, category VARCHAR(60) NOT NULL,
  unit_price DECIMAL(10,2) NOT NULL, INDEX idx_products_category (category));
CREATE TABLE orders (
  order_id INT AUTO_INCREMENT PRIMARY KEY, customer_id INT NOT NULL,
  order_date DATE NOT NULL, status VARCHAR(20) NOT NULL, total_amount DECIMAL(10,2) NOT NULL,
  INDEX idx_orders_customer (customer_id), INDEX idx_orders_date (order_date),
  FOREIGN KEY (customer_id) REFERENCES customers(customer_id));
CREATE TABLE order_items (
  order_item_id INT AUTO_INCREMENT PRIMARY KEY, order_id INT NOT NULL, product_id INT NOT NULL,
  quantity INT NOT NULL, unit_price DECIMAL(10,2) NOT NULL,
  INDEX idx_items_order (order_id), INDEX idx_items_product (product_id),
  FOREIGN KEY (order_id) REFERENCES orders(order_id),
  FOREIGN KEY (product_id) REFERENCES products(product_id));
