import sqlite3
from pathlib import Path
from sqlite3 import Row
from contextlib import closing
import os

PROJECT_ROOT = Path(__file__).parent.parent
DB_PATH = Path(os.getenv("SHOP_DB", str(PROJECT_ROOT / "shop.db")))

def _get_conn() -> sqlite3.Connection:
    uri=f"file:{DB_PATH.as_posix()}?mode=ro"
    conn=sqlite3.connect(uri,uri=True)
    conn.row_factory=sqlite3.Row
    return conn

def fetch_order(order_id:int)->Row|None:
    sql = "select * from orders where id = ?"
    with closing(_get_conn()) as c:
        cur=c.execute(sql,(order_id,))
        return cur.fetchone()

def fetch_order_items(order_id:int)->list[Row]:
    sql = "select * from order_items where order_id = ?"
    with closing(_get_conn()) as c:
        cur = c.execute(sql, (order_id,))
        return cur.fetchall()

def fetch_stock(product_id:int)->int |None:
    sql = "select stock from products where id = ?"
    with closing(_get_conn()) as c:
        cur=c.execute(sql,(product_id,))
        row=cur.fetchone()
        if not row:
            return None
        return row['stock']

def assert_order_in_db(order_id:int,*,status:str,total_cents:int):
    order=fetch_order(order_id)
    if not order:
        raise AssertionError(f'校验失败：订单{order_id}在数据库中不存在')
    actual_status=order['status']
    actual_cents=order['total_cents']
    if actual_status!=status or actual_cents!=total_cents:
        raise AssertionError(
            f"订单存在但字段不匹配：\n"
            f"预期 status={status},total_cents={total_cents}\n"
            f"实际 status={actual_status},total_cents={actual_cents}\n"
        )
