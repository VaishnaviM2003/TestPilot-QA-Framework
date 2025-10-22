from __future__ import annotations
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import or_
from ..db import get_db
from ..models import Customer
from ..schemas import CustomerCreate, CustomerOut
from ..exceptions import ConflictError

router = APIRouter(prefix="/customers", tags=["customers"])

@router.get("/", response_model=List[CustomerOut])
def list_customers(
    q: Optional[str] = Query(None, description="Search by name or email"),
    db: Session = Depends(get_db)
) -> List[CustomerOut]:
    """List/search customers (supports simple conditions & LIKE queries)."""
    query = db.query(Customer)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Customer.name.like(like), Customer.email.like(like)))
    return query.order_by(Customer.id.desc()).all()

@router.post("/", response_model=CustomerOut, status_code=status.HTTP_201_CREATED)
def create_customer(payload: CustomerCreate, db: Session = Depends(get_db)) -> CustomerOut:
    """Create customer; raises conflict if email already exists (constraint demo)."""
    if db.query(Customer).filter(Customer.email == payload.email.lower()).first():
        raise HTTPException(status_code=409, detail="Email already exists")
    cust = Customer(name=payload.name, email=payload.email.lower(), phone=payload.phone)
    db.add(cust)
    db.commit()
    db.refresh(cust)
    return cust
