from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Product
from ..schemas import ProductOut, ProductPage

router = APIRouter(tags=["products"])


def product_out(product: Product) -> dict:
    return {
        "id": product.id,
        "name": product.name,
        "price": product.price_cents / 100,
        "stock": product.stock,
        "category": product.category,
    }


@router.get("/products", response_model=ProductPage, summary="商品列表（分页 + 筛选 + 搜索）")
def list_products(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    category: Optional[str] = None,
    keyword: Optional[str] = None,
    db: Session = Depends(get_db),
) -> dict:
    query = db.query(Product)
    if category:
        query = query.filter(Product.category == category)
    if keyword:
        query = query.filter(or_(Product.name.contains(keyword)))
    total = query.count()
    rows = (
        query.order_by(Product.id)
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )
    return {
        "items": [product_out(p) for p in rows],
        "total": total,
        "page": page,
        "size": size,
    }


@router.get("/products/{product_id}", response_model=ProductOut, summary="商品详情")
def get_product(product_id: int, db: Session = Depends(get_db)) -> dict:
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="商品不存在")
    return product_out(product)
