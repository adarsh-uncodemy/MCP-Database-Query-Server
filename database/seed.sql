USE company_analytics;
INSERT INTO customers (customer_id, full_name, email, city, created_at) VALUES
(1,'Asha Example','asha@example.com','Delhi','2025-01-05'),
(2,'Ben Sample','ben@example.com','Mumbai','2025-01-20'),
(3,'Chitra Demo','chitra@example.com','Pune','2025-02-11'),
(4,'Dev Test','dev@example.com','Delhi','2025-03-02'),
(5,'Esha Fictional','esha@example.com','Chennai','2025-03-15');
INSERT INTO products (product_id, product_name, category, unit_price) VALUES
(1,'Laptop',   'Electronics', 900.00),(2,'Mouse','Electronics', 25.00),
(3,'Desk',     'Furniture',   300.00),(4,'Notebook','Stationery', 5.00),
(5,'Headphones','Electronics', 80.00);
INSERT INTO orders (order_id, customer_id, order_date, status, total_amount) VALUES
(1,1,'2025-01-10','completed',950.00),(2,2,'2025-02-01','completed',300.00),
(3,3,'2025-02-20','completed',130.00),(4,1,'2025-03-03','shipped',25.00),
(5,4,'2025-03-10','pending',900.00),(6,2,'2025-03-18','completed',100.00);
INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
(1,1,1,900.00),(1,2,2,25.00),(2,3,1,300.00),(3,5,1,80.00),(3,4,10,5.00),
(4,2,1,25.00),(5,1,1,900.00),(6,4,4,5.00),(6,5,1,80.00);
