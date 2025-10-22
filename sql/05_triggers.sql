USE capstone;
DELIMITER $$

-- BEFORE INSERT: normalize email, set timestamps
CREATE TRIGGER trg_customers_bi
BEFORE INSERT ON customers
FOR EACH ROW
BEGIN
  SET NEW.email = LOWER(TRIM(NEW.email));
  SET NEW.created_at = NOW();
END$$

-- BEFORE UPDATE: set updated_at
CREATE TRIGGER trg_customers_bu
BEFORE UPDATE ON customers
FOR EACH ROW
BEGIN
  SET NEW.updated_at = NOW();
END$$

-- Simple audit table + AFTER UPDATE trigger
CREATE TABLE IF NOT EXISTS customer_audit (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  customer_id BIGINT NOT NULL,
  old_email VARCHAR(255),
  new_email VARCHAR(255),
  changed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TRIGGER trg_customers_au
AFTER UPDATE ON customers
FOR EACH ROW
BEGIN
  IF OLD.email <> NEW.email THEN
    INSERT INTO customer_audit(customer_id, old_email, new_email)
    VALUES(OLD.id, OLD.email, NEW.email);
  END IF;
END$$

DELIMITER ;
