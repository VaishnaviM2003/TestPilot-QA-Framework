USE capstone;
DELIMITER $$

DROP PROCEDURE IF EXISTS sp_create_order $$
CREATE PROCEDURE sp_create_order(
  IN p_customer_id BIGINT,
  IN p_product_id BIGINT,
  IN p_qty INT
)
BEGIN
  DECLARE v_price DECIMAL(10,2);
  DECLARE v_order_id BIGINT;

  -- Validate & lock product row for price/stock read
  SELECT price INTO v_price FROM products WHERE id = p_product_id FOR UPDATE;
  IF v_price IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Invalid product';
  END IF;

  -- Decrement stock atomically; fail if not enough
  UPDATE products
    SET stock_qty = stock_qty - p_qty
    WHERE id = p_product_id AND stock_qty >= p_qty;
  IF ROW_COUNT() = 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Insufficient stock';
  END IF;

  -- Create order header
  INSERT INTO orders(customer_id, order_total, status)
  VALUES(p_customer_id, 0, 'created');
  SET v_order_id = LAST_INSERT_ID();

  -- Create order item
  INSERT INTO order_items(order_id, product_id, quantity, unit_price)
  VALUES(v_order_id, p_product_id, p_qty, v_price);

  -- Compute order total
  UPDATE orders
  SET order_total = (
    SELECT SUM(quantity * unit_price) FROM order_items WHERE order_id = v_order_id
  )
  WHERE id = v_order_id;

  -- Return the new id
  SELECT v_order_id AS order_id;
END $$
DELIMITER ;
