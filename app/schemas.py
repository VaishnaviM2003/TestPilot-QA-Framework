# app/schemas.py
from __future__ import annotations
from decimal import Decimal
from enum import Enum
from typing import Optional, List
from datetime import date

from pydantic import BaseModel, Field, EmailStr, field_serializer
from pydantic.config import ConfigDict  # Pydantic v2


# -------------------- Auth / Users --------------------
class Role(str, Enum):
    admin = "admin"
    tester = "tester"
    viewer = "viewer"


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=64)
    email: EmailStr
    password: str = Field(min_length=6)
    role: Role = Role.tester


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    email: EmailStr
    role: Role


# -------------------- Customers --------------------
class CustomerCreate(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None


class CustomerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: EmailStr
    phone: Optional[str] = None
    status: str


# -------------------- Products --------------------
class ProductCreate(BaseModel):
    sku: str
    name: str
    category: Optional[str] = None
    price: Decimal
    stock_qty: int


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    sku: str
    name: str
    category: Optional[str] = None
    price: Decimal
    stock_qty: int

    # Emit Decimal as number (float) in JSON
    @field_serializer("price")
    def _ser_price(self, v: Decimal) -> float:
        return float(v)


# -------------------- Auth payloads --------------------
class LoginRequest(BaseModel):
    username_or_email: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# -------------------- Orders --------------------
class OrderItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    product_id: int
    quantity: int
    unit_price: Decimal

    @field_serializer("unit_price")
    def _ser_unit_price(self, v: Decimal) -> float:
        return float(v)


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    customer_id: int
    order_total: Decimal
    status: str
    items: List[OrderItemOut] = []

    @field_serializer("order_total")
    def _ser_order_total(self, v: Decimal) -> float:
        return float(v)


class OrderCreate(BaseModel):
    customer_id: int
    product_id: int
    qty: int


# -------------------- Metrics --------------------
class MetricsSummary(BaseModel):
    total_customers: int
    total_products: int
    total_orders: int
    revenue_total: Decimal
    avg_order_value: Decimal

    @field_serializer("revenue_total")
    def _ser_revenue_total(self, v: Decimal) -> float:
        return float(v)

    @field_serializer("avg_order_value")
    def _ser_aov(self, v: Decimal) -> float:
        return float(v)


class OrdersByDayItem(BaseModel):
    day: date
    orders: int
    revenue: Decimal

    @field_serializer("revenue")
    def _ser_rev(self, v: Decimal) -> float:
        return float(v)


class TopProductItem(BaseModel):
    product_id: int
    sku: str
    name: str
    qty_sold: int
    revenue: Decimal

    @field_serializer("revenue")
    def _ser_top_rev(self, v: Decimal) -> float:
        return float(v)


class CategoryRevenueItem(BaseModel):
    category: str | None
    revenue: Decimal

    @field_serializer("revenue")
    def _ser_cat_rev(self, v: Decimal) -> float:
        return float(v)


class ActiveCustomerItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    lifetime_value: Decimal

    @field_serializer("lifetime_value")
    def _ser_ltv(self, v: Decimal) -> float:
        return float(v)
