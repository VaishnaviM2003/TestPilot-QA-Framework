from __future__ import annotations
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session, joinedload

from ..db import get_db
from ..models import Order, OrderItem
from ..schemas import OrderCreate, OrderOut

router = APIRouter(prefix="/orders", tags=["orders"])

@router.post("/", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate, db: Session = Depends(get_db)) -> OrderOut:
    """
    Robust CALL to MySQL stored procedure `sp_create_order`.
    - Advances through any empty result sets until we find the one with 'order_id'
    - Supports tuple- and dict-style rows
    - Plays well with the test transaction (no COMMIT inside the SP)
    """
    try:
        # Use the raw PyMySQL connection under SQLAlchemy's session/transaction
        raw_conn = db.connection().connection

        with raw_conn.cursor() as cur:
            # Call the procedure
            cur.callproc("sp_create_order", (payload.customer_id, payload.product_id, payload.qty))

            # Move to the result set which actually contains 'order_id'
            order_id = None
            while True:
                # If there is a result set, cur.description is not None
                if cur.description:
                    colnames = [col[0] for col in cur.description]  # [(name, type_code, ...)]
                    if "order_id" in colnames:
                        row = cur.fetchone()
                        if not row:
                            raise HTTPException(status_code=500, detail="Stored procedure returned no row for order_id")

                        if isinstance(row, (tuple, list)):
                            order_id = row[colnames.index("order_id")]
                        elif isinstance(row, dict):
                            order_id = row.get("order_id")
                        else:
                            # Fallback: try attribute access
                            order_id = getattr(row, "order_id", None)
                        break  # we found it; stop scanning result sets

                # Advance to the next result set; if none, break
                if not cur.nextset():
                    break

            if not order_id:
                raise HTTPException(
                    status_code=500,
                    detail="Stored procedure completed but 'order_id' was not found in any result set",
                )

        # Expire ORM state (in case other tables changed) and load the order with items
        db.expire_all()
        order = (
            db.query(Order)
              .options(joinedload(Order.items))
              .filter(Order.id == int(order_id))
              .first()
        )
        if not order:
            raise HTTPException(status_code=404, detail=f"Order not found after creation, id={order_id}")

        return order

    except HTTPException:
        raise
    except Exception as ex:
        # Surface MySQL messages clearly to help debugging in tests
        raise HTTPException(status_code=400, detail=str(ex))

@router.get("/", response_model=List[OrderOut])
def list_orders(db: Session = Depends(get_db)) -> List[OrderOut]:
    """List orders with their items (simple joinload)."""
    orders = db.query(Order).options(joinedload(Order.items)).order_by(Order.id.desc()).all()
    return orders
