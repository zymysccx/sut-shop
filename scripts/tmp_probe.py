import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent[1] / "shop.db"
conn = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
conn.row_factory = sqlite3.Row

cur=conn.execute("select * from orders order by id desc limit 1")
order=cur.fetchone()
print(dict(order))

cur=conn.execute("select * from order_items where order_id = 1")
item_list=cur.fetchall()
for item in item_list:
    print('订单项:',dict(item))

for item in item_list:
    cur=conn.execute('select id, stock from products where id = 1')
    stock=cur.fetchone()
    print('商品库存:',dict(stock))
conn.close()