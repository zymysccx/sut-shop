from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..db import get_db
from ..deps import get_current_user
from ..models import Order, OrderItem, Product, User
from ..schemas import OrderCreate, OrderOut, OrderPage

router = APIRouter(tags=["orders"])

PROMOTION_THRESHOLD_CENTS = 20000  # 满 200 元
PROMOTION_DISCOUNT_CENTS = 2000    # 减 20 元


def order_out(order: Order) -> dict:
    return {
        "id": order.id,
        "status": order.status,
        "total_amount": order.total_cents / 100,
        "created_at": order.created_at.isoformat(),
        "items": [
            {
                "product_id": item.product_id,
                "name": item.product.name if item.product else "",
                "quantity": item.quantity,
                "unit_price": item.unit_price_cents / 100,
                "subtotal": item.unit_price_cents * item.quantity / 100,
            }
            for item in order.items
        ],
    }


@router.post(
    "/orders",
    response_model=OrderOut,
    status_code=status.HTTP_201_CREATED,
    summary="创建订单（登录后）",
)
def create_order(
    payload: OrderCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    total_cents = 0
    rows: list[OrderItem] = []

    for line in payload.items:
        product = db.get(Product, line.product_id)
        if product is None:
            raise HTTPException(status_code=404, detail=f"商品 {line.product_id} 不存在")
        if line.quantity > product.stock:
            raise HTTPException(
                status_code=400,
                detail=f"商品「{product.name}」库存不足，当前库存 {product.stock}",
            )
        product.stock -= line.quantity
        total_cents += product.price_cents * line.quantity
        rows.append(
            OrderItem(
                product_id=product.id,
                quantity=line.quantity,
                unit_price_cents=product.price_cents,
            )
        )

    if total_cents > PROMOTION_THRESHOLD_CENTS:
        total_cents -= PROMOTION_DISCOUNT_CENTS

    order = Order(user_id=user.id, status="PENDING", total_cents=total_cents)
    db.add(order)
    db.flush()
    for row in rows:
        row.order_id = order.id
        db.add(row)
    db.commit()
    db.refresh(order)
    return order_out(order)


@router.get("/orders", response_model=OrderPage, summary="我的订单列表")
def list_orders(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    query = db.query(Order).filter(Order.user_id == user.id)
    total = query.count()
    rows = (
        query.order_by(Order.id.desc())
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )
    return {
        "items": [order_out(o) for o in rows],
        "total": total,
        "page": page,
        "size": size,
    }


@router.get("/orders/{order_id}", response_model=OrderOut, summary="订单详情")
def get_order(
    order_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    order = db.get(Order, order_id)
    if order is None or order.user_id != user.id:
        raise HTTPException(status_code=404, detail="订单不存在")
    return order_out(order)


@router.post("/orders/{order_id}/pay", response_model=OrderOut, summary="支付订单")
def pay_order(
    order_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    order = db.get(Order, order_id)
    if order is None or order.user_id != user.id:
        raise HTTPException(status_code=404, detail="订单不存在")
    if order.status != "PENDING":
        raise HTTPException(status_code=400, detail=f"当前状态 {order.status} 不能支付")
    order.status = "PAID"
    db.commit()
    db.refresh(order)
    return order_out(order)


@router.post("/orders/{order_id}/cancel", response_model=OrderOut, summary="取消订单")
def cancel_order(
    order_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="订单不存在")
    if order.status != "PENDING":
        raise HTTPException(status_code=400, detail=f"当前状态 {order.status} 不能取消")
    order.status = "CANCELLED"
    order.cancelled_at = datetime.utcnow()
    db.commit()
    db.refresh(order)
    return order_out(order)
