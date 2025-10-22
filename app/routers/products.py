from __future__ import annotations
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from ..db import get_db
from ..models import Product
from ..schemas import ProductCreate, ProductOut

router = APIRouter(prefix="/products", tags=["products"])

@router.get("/", response_model=List[ProductOut])
def list_products(
    name: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    db: Session = Depends(get_db)
) -> List[ProductOut]:
    """Retrieve products filtered by name/category; demonstrates conditional queries."""
    query = db.query(Product)
    if name:
        query = query.filter(Product.name.like(f"%{name}%"))
    if category:
        query = query.filter(Product.category == category)
    return query.order_by(Product.id.desc()).all()

@router.post("/", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
def create_product(payload: ProductCreate, db: Session = Depends(get_db)) -> ProductOut:
    """Insert product with constraints and basic validation."""
    prod = Product(
        sku=payload.sku, name=payload.name, category=payload.category,
        price=payload.price, stock_qty=payload.stock_qty
    )
    db.add(prod)
    db.commit()
    db.refresh(prod)
    return prod
