"""Stage 3-③：订单接口的用例。

注意：这个系统是「真」扣库存的，用例每跑一次，库存就少一点。
跑多了就删掉 shop.db 重启服务，重置数据。
"""
import pytest

import helpers


# ---------- 创建订单 ----------

def test_create_order_success(token):
    product = helpers.cheap_product()
    order=None
    try:
        resp = helpers.create_order(token, [{"product_id": product["id"], "quantity": 2}])
        assert resp.status_code == 201, resp.text
        order = resp.json()
        assert order["status"] == "PENDING"
        assert order["total_amount"] == round(product["price"] * 2, 2)
        assert len(order["items"]) == 1
        assert order["items"][0]["product_id"] == product["id"]
    finally:
        if order:
            helpers.cancel_order(token, order["id"])



def test_create_order_without_token():
    import requests

    resp = requests.post(
        f"{helpers.BASE_URL}/api/orders",
        json={"items": [{"product_id": 1, "quantity": 1}]},
        timeout=5,
    )

    assert resp.status_code == 401, resp.text


def test_create_order_product_not_found(token):
    resp = helpers.create_order(token, [{"product_id": 999999, "quantity": 1}])

    assert resp.status_code == 404, resp.text


def test_create_order_out_of_stock(token):
    product = helpers.out_of_stock_product()

    resp = helpers.create_order(token, [{"product_id": product["id"], "quantity": 1}])

    assert resp.status_code == 400, resp.text
    assert "库存" in resp.json()["detail"]


def test_create_order_quantity_zero(token):
    product = helpers.cheap_product()

    resp = helpers.create_order(token, [{"product_id": product["id"], "quantity": 0}])

    assert resp.status_code == 422, resp.text


def test_create_order_empty_items(token):
    resp = helpers.create_order(token, [])

    assert resp.status_code == 422, resp.text


# ---------- 查询订单 ----------

def test_list_my_orders(token):
    resp = helpers.list_orders(token)

    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["page"] == 1
    assert isinstance(body["items"], list)


def test_get_other_users_order_returns_404(created_order):
    bob = helpers.token_of("bob", "bob123")

    order =created_order

    resp = helpers.get_order(bob, order["id"])

    assert resp.status_code == 404, "别人的订单应该查不到"


# ---------- 取消订单 ----------

def test_cancel_order(token, created_order):
    resp = helpers.cancel_order(token, created_order["id"])
    assert resp.status_code == 200, resp.text
    assert resp.json()["status"] == "CANCELLED"

def test_cancel_order_twice(token,created_order):
    order = created_order
    helpers.cancel_order(token, order["id"])

    resp = helpers.cancel_order(token, order["id"])

    assert resp.status_code == 400, resp.text


# ---------- 支付 ----------

def test_pay_order(token,created_order):
    order = created_order

    resp = helpers.pay_order(token, order["id"])

    assert resp.status_code == 200, resp.text
    assert resp.json()["status"] == "PAID"


def test_cancel_paid_order(token,created_order):
    order = created_order

    helpers.pay_order(token, order["id"])

    resp = helpers.cancel_order(token, order["id"])

    assert resp.status_code == 400, "已支付的订单不允许取消"


# TODO（Stage 3 加练）：再自己补 3 条用例，见聊天里的三个提示。
# 它们会让你的测试变红 —— 记住：红不一定是写错了。

@pytest.mark.xfail(strict=True, reason="满减边界200处理错误")
def test_full_reduction_boundary(token):
    items=[
        {'product_id':3,'quantity':1},
        {'product_id':7,'quantity':1},
    ]
    r=helpers.create_order(token,items)
    assert r.status_code==201,r.text
    order=r.json()
    try:
        assert  order['total_amount']==180,f"预期180，实际:{order['total_amount']}"
    finally:
        helpers.cancel_order(token, order["id"])

@pytest.mark.xfail(strict=True, reason="取消订单库存没有回滚")
def test_stock_rollback_after_cancel(token):
    product=helpers.cheap_product()
    p_id=product['id']
    before=helpers.get_product(p_id).json()['stock']
    if before < 2:
        pytest.skip(f"库存不足，当前{before}，本用例需要至少2")
    #下单
    r=helpers.create_order(token,[{'product_id':p_id,'quantity':2}])
    assert r.status_code==201,r.text
    order=r.json()
    #取消下单
    helpers.cancel_order(token,order['id'])
    #取消后库存
    after=helpers.get_product(p_id).json()['stock']

    assert after==before,f"库存没有回滚，之前：{before},现在：{after}"

@pytest.mark.xfail(strict=True, reason="越权取消没有拦截")
def test_order_cancel_forbidden_cross_user(token,created_order):
    token_alice=token
    token_bob=helpers.token_of(helpers.SECOND_USER[0],helpers.SECOND_USER[1])

    #alice创建订单，bob取消
    order=created_order
    r=helpers.cancel_order(token_bob,order['id'])
    assert r.status_code in (403,404),f"越权取消没有拦截，状态码:{r.status_code}"