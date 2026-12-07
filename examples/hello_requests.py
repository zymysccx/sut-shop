"""Stage 2 的起点示例：只用 requests，把一条链路走通。

先跑这个，确认「能登录、能查商品、能下单」，再照着它把 Stage 2 剩下的步骤补完。
运行：python examples/hello_requests.py
"""
import sys
import requests

BASE_URL = "http://127.0.0.1:8000"


def main() -> int:
    # 1. 登录，拿 token
    resp = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"username": "alice", "password": "alice123"},
        timeout=5,
    )
    print("login:", resp.status_code, resp.json())
    if resp.status_code != 200:
        print("登录失败，先确认服务起来了吗？")
        return 1
    token = resp.json()["access_token"]

    # 2. 带 token 访问需要登录的接口
    headers = {"Authorization": f"Bearer {token}"}

    # 3. 查商品列表
    resp = requests.get(f"{BASE_URL}/api/products", params={"size": 20}, timeout=5)
    products = resp.json()["items"]
    print("products:", resp.status_code, "共", len(products), "件")
    # 找一件便宜且有库存的（总价控制在 200 元以内，避免触发满减，先把主流程跑通）
    target = next(p for p in products if p["stock"] >= 2 and p["price"] <= 50)
    print("挑中:", target["name"], target["price"], "库存", target["stock"])

    # 4. 下单
    resp = requests.post(
        f"{BASE_URL}/api/orders",
        headers=headers,
        json={"items": [{"product_id": target["id"], "quantity": 2}]},
        timeout=5,
    )
    print("create order:", resp.status_code, resp.json())
    order = resp.json()

    # 5. 断言：状态码、订单状态、金额
    assert resp.status_code == 201, resp.text
    assert order["status"] == "PENDING"
    assert order["total_amount"] == round(target["price"] * 2, 2), (
        order["total_amount"],
        target["price"] * 2,
    )

    # 6. 查订单详情
    resp = requests.get(f"{BASE_URL}/api/orders/{order['id']}", headers=headers, timeout=5)
    print("get order:", resp.status_code, resp.json()["status"])

    # 7. 取消订单
    resp = requests.post(
        f"{BASE_URL}/api/orders/{order['id']}/cancel", headers=headers, timeout=5
    )
    print("cancel:", resp.status_code, resp.json()["status"])
    assert resp.json()["status"] == "CANCELLED"

    print("\n链路跑通 ✅  接下来：把每一步改成 pytest 用例（Stage 3）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
