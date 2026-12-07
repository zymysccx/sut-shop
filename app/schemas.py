from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str = Field(..., examples=["alice"])
    password: str = Field(..., examples=["alice123"])


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class ProductOut(BaseModel):
    id: int
    name: str
    price: float
    stock: int
    category: str


class ProductPage(BaseModel):
    items: List[ProductOut]
    total: int
    page: int
    size: int


class OrderItemIn(BaseModel):
    product_id: int
    quantity: int = Field(..., ge=1, le=99)


class OrderCreate(BaseModel):
    items: List[OrderItemIn] = Field(..., min_length=1)


class OrderItemOut(BaseModel):
    product_id: int
    name: str
    quantity: int
    unit_price: float
    subtotal: float


class OrderOut(BaseModel):
    id: int
    status: str
    total_amount: float
    created_at: str
    items: List[OrderItemOut]


class OrderPage(BaseModel):
    items: List[OrderOut]
    total: int
    page: int
    size: int
