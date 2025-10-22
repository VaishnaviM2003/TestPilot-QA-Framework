USE capstone;

START TRANSACTION;
INSERT INTO users (username, email, password_hash, role)
VALUES
  ('admin', 'admin@example.com', '$2b$12$replace_me_bcrypt', 'admin'),
  ('qa',    'qa@example.com',    '$2b$12$replace_me_bcrypt', 'tester')
ON DUPLICATE KEY UPDATE username = VALUES(username);

INSERT INTO customers (name, email, phone, status)
VALUES
  ('Alice Doe', 'alice@example.com', '111-222-3333', 'active'),
  ('Bob Roe',   'bob@example.com',   '222-333-4444', 'active')
ON DUPLICATE KEY UPDATE name = VALUES(name);

INSERT INTO products (sku, name, category, price, stock_qty)
VALUES
  ('SKU-1001','Cotton T-Shirt','Apparel', 499.00, 100),
  ('SKU-1002','Sneakers','Footwear', 2499.00, 50),
  ('SKU-1003','Denim Jeans','Apparel', 1799.00, 35)
ON DUPLICATE KEY UPDATE name = VALUES(name);

COMMIT;
