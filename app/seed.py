from __future__ import annotations

from sqlalchemy.orm import Session

from .models import Product, User
from .security import hash_password


def seed_if_empty(db: Session) -> None:
    if db.query(Product).count() > 0:
        return

    db.add_all(
        [
            User(username="alice", password_hash=hash_password("alice123")),
            User(username="bob", password_hash=hash_password("bob123")),
        ]
    )

    # 价格单位：分。故意留几个边界：库存 0、库存 1、单价 199、99+101=200
    products = [
        ("iPhone 15", 599900, 10, "phone"),
        ("机械键盘", 39900, 5, "accessory"),
        ("无线鼠标", 9900, 50, "accessory"),
        ("4K 显示器", 129900, 3, "display"),
        ("USB-C 数据线", 1990, 100, "accessory"),
        ("降噪耳机", 89900, 0, "audio"),
        ("笔记本支架", 10100, 1, "accessory"),
        ("移动电源", 19900, 20, "accessory"),
    ]
    for name, price_cents, stock, category in products:
        db.add(Product(name=name, price_cents=price_cents, stock=stock, category=category))

    db.commit()
