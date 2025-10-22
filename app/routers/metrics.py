from __future__ import annotations
from typing import List
from decimal import Decimal
from datetime import date, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..db import get_db
from ..schemas import (
    MetricsSummary, OrdersByDayItem, TopProductItem,
    CategoryRevenueItem, ActiveCustomerItem
)

router = APIRouter(prefix="/metrics", tags=["metrics"])

@router.get("/summary", response_model=MetricsSummary)
def metrics_summary(db: Session = Depends(get_db)) -> MetricsSummary:
    """
    KPI snapshot:
    - totals (customers/products/orders)
    - revenue_total
    - average order value
    """
    # totals
    totals_sql = text("""
        SELECT
          (SELECT COUNT(*) FROM customers) AS total_customers,
          (SELECT COUNT(*) FROM products)  AS total_products,
          (SELECT COUNT(*) FROM orders)    AS total_orders
    """)
    t = db.execute(totals_sql).mappings().first()

    # revenue
    revenue_sql = text("""
        SELECT
          COALESCE(SUM(order_total), 0) AS revenue_total,
          COALESCE(AVG(order_total), 0) AS avg_order_value
        FROM orders
        WHERE status IN ('created', 'paid', 'shipped')  -- exclude cancelled
    """)
    r = db.execute(revenue_sql).mappings().first()

    return MetricsSummary(
        total_customers = t["total_customers"],
        total_products  = t["total_products"],
        total_orders    = t["total_orders"],
        revenue_total   = Decimal(str(r["revenue_total"] or 0)),
        avg_order_value = Decimal(str(r["avg_order_value"] or 0)),
    )

@router.get("/orders-by-day", response_model=List[OrdersByDayItem])
def orders_by_day(
    days: int = Query(14, ge=1, le=90, description="Number of days to include (1..90)"),
    db: Session = Depends(get_db)
) -> List[OrdersByDayItem]:
    """
    Orders & revenue grouped by day for the last N days (default 14).
    Demonstrates DATE() + group functions.
    """
    sql = text("""
        SELECT
          DATE(created_at) AS day,
          COUNT(*) AS orders,
          COALESCE(SUM(order_total), 0) AS revenue
        FROM orders
        WHERE created_at >= CURDATE() - INTERVAL :days DAY
          AND status IN ('created','paid','shipped')
        GROUP BY DATE(created_at)
        ORDER BY day ASC
    """)
    rows = db.execute(sql, {"days": days}).mappings().all()
    return [OrdersByDayItem(day=row["day"], orders=row["orders"], revenue=Decimal(str(row["revenue"]))) for row in rows]

@router.get("/top-products", response_model=List[TopProductItem])
def top_products(
    limit: int = Query(5, ge=1, le=50),
    db: Session = Depends(get_db)
) -> List[TopProductItem]:
    """
    Top products by quantity and revenue (join orders -> order_items -> products).
    """
    sql = text("""
        SELECT
          p.id AS product_id, p.sku, p.name,
          COALESCE(SUM(oi.quantity), 0) AS qty_sold,
          COALESCE(SUM(oi.quantity * oi.unit_price), 0) AS revenue
        FROM products p
        JOIN order_items oi ON oi.product_id = p.id
        JOIN orders o ON o.id = oi.order_id AND o.status IN ('created','paid','shipped')
        GROUP BY p.id, p.sku, p.name
        ORDER BY qty_sold DESC, revenue DESC
        LIMIT :limit
    """)
    rows = db.execute(sql, {"limit": limit}).mappings().all()
    return [
        TopProductItem(
            product_id=row["product_id"],
            sku=row["sku"],
            name=row["name"],
            qty_sold=row["qty_sold"],
            revenue=Decimal(str(row["revenue"]))
        ) for row in rows
    ]

@router.get("/category-revenue", response_model=List[CategoryRevenueItem])
def category_revenue(db: Session = Depends(get_db)) -> List[CategoryRevenueItem]:
    """
    Revenue grouped by product category.
    Demonstrates joins + SUM + GROUP BY on a text field that can be NULL.
    """
    sql = text("""
        SELECT
          p.category AS category,
          COALESCE(SUM(oi.quantity * oi.unit_price), 0) AS revenue
        FROM order_items oi
        JOIN orders o ON o.id = oi.order_id AND o.status IN ('created','paid','shipped')
        JOIN products p ON p.id = oi.product_id
        GROUP BY p.category
        ORDER BY revenue DESC
    """)
    rows = db.execute(sql).mappings().all()
    return [CategoryRevenueItem(category=row["category"], revenue=Decimal(str(row["revenue"]))) for row in rows]

@router.get("/active-customers", response_model=List[ActiveCustomerItem])
def active_customers_view(db: Session = Depends(get_db)) -> List[ActiveCustomerItem]:
    """
    Reads from the view `active_customers_vw` (created in sql/03_views.sql).
    Demonstrates VIEW + GROUP SUM of lifetime revenue.
    """
    sql = text("""
        SELECT id, name, email, COALESCE(lifetime_value, 0) AS lifetime_value
        FROM active_customers_vw
        ORDER BY lifetime_value DESC, id ASC
    """)
    rows = db.execute(sql).mappings().all()
    return [
        ActiveCustomerItem(
            id=row["id"],
            name=row["name"],
            email=row["email"],
            lifetime_value=Decimal(str(row["lifetime_value"]))
        ) for row in rows
    ]
