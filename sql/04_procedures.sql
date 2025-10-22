USE capstone;
DELIMITER $$

-- Stored procedure: add a customer with minimal validation
CREATE PROCEDURE sp_add_customer(
  IN p_name VARCHAR(120),
  IN p_email VARCHAR(255),
  IN p_phone VARCHAR(32)
)
BEGIN
  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    -- Simple rollback handler
    ROLLBACK;
    RESIGNAL;
  END;

  START TRANSACTION;
    IF p_name IS NULL OR LENGTH(TRIM(p_name)) = 0 THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Name is required';
    END IF;

    SET p_email = LOWER(TRIM(p_email));
    INSERT INTO customers(name, email, phone, status)
    VALUES(p_name, p_email, p_phone, 'active');
  COMMIT;
END$$

-- Stored procedure: place order (demonstrates joins, updates, and transaction)
CREATE PROCEDURE sp_create_order(
  IN p_customer_id BIGINT,
  IN p_product_id BIGINT,
  IN p_qty INT
)
BEGIN
  DECLARE v_price DECIMAL(10,2);

  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    ROLLBACK;
    RESIGNAL;
  END;

  START TRANSACTION;
    SELECT price INTO v_price FROM products WHERE id = p_product_id FOR UPDATE;
    IF v_price IS NULL THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Invalid product';
    END IF;
    UPDATE products SET stock_qty = stock_qty - p_qty WHERE id = p_product_id AND stock_qty >= p_qty;
    IF ROW_COUNT() = 0 THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Insufficient stock';
    END IF;

    INSERT INTO orders(customer_id, order_total, status)
    VALUES(p_customer_id, 0, 'created');

    INSERT INTO order_items(order_id, product_id, quantity, unit_price)
    VALUES(LAST_INSERT_ID(), p_product_id, p_qty, v_price);

    UPDATE orders
    SET order_total = (
      SELECT SUM(quantity * unit_price) FROM order_items WHERE order_id = orders.id
    )
    WHERE id = LAST_INSERT_ID();
  COMMIT;
END$$

DELIMITER ;
