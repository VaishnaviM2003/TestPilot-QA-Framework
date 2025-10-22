USE capstone;

-- VIEW: active customers with recent order totals (group functions, joins)
CREATE OR REPLACE VIEW active_customers_vw AS
SELECT
  c.id,
  c.name,
  c.email,
  SUM(oi.quantity * oi.unit_price) AS lifetime_value
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
LEFT JOIN order_items oi ON oi.order_id = o.id
WHERE c.status = 'active'
GROUP BY c.id, c.name, c.email;
