import pytest
import helpers
from utils.db import (
    assert_order_in_db, fetch_order, fetch_order_items, fetch_stock,
)
import allure

#校验数据库 持久化结果

PRODUCT_ID = 5

@allure.epic("SUT Shop")
@allure.feature("订单")
@allure.story("创建订单-持久化")
@allure.title("下单后订单、订单项、库存正确落库")
@allure.severity(allure.severity_level.CRITICAL)
def test_create_order_persisted_in_db(order_factory):
    with allure.step("读取下单前库存"):
        stock_before = fetch_stock(PRODUCT_ID)
        assert stock_before is not None

    with allure.step("调用下单接口"):
        resp = order_factory([{"product_id": PRODUCT_ID, "quantity": 2}])
        assert resp.status_code == 201, resp.text
        order = resp.json()

        # 第一层：接口契约
    with allure.step("检验接口返回契约"):
        assert order["total_amount"] == pytest.approx(39.80)

    with allure.step("断言订单主表"):
        # 第二层：订单主表
        assert_order_in_db(order["id"], status="PENDING", total_cents=3980)
    with allure.step("断言订单项"):
        # 第三层：订单项（subtotal 不落库，用单价×数量自己算）
        items = fetch_order_items(order["id"])
        assert len(items) == 1
        assert items[0]["product_id"] == PRODUCT_ID
        assert items[0]["quantity"] == 2
        assert items[0]["unit_price_cents"] == 1990
    with allure.step("断言库存"):
        # 第四层：库存副作用
        assert fetch_stock(PRODUCT_ID) == stock_before - 2

@allure.epic("SUT Shop")
@allure.feature("订单")
@allure.story("取消订单-持久化")
@allure.title("取消订单后订单状态、取消时间正确落库")
@allure.severity(allure.severity_level.CRITICAL)
def test_cancel_order_status_persisted_in_db(order_factory, token):
    with allure.step("创建订单"):
        resp = order_factory([{"product_id": PRODUCT_ID, "quantity": 1}])
        assert resp.status_code == 201, resp.text
        order_id = resp.json()["id"]
    with allure.step("调用取消订单接口"):
        cancel = helpers.cancel_order(token, order_id)
        assert cancel.status_code == 200, cancel.text
    with allure.step("校验数据库：订单状态CANCELLED"):
        assert_order_in_db(order_id, status="CANCELLED", total_cents=1990)
    with allure.step("校验数据库：存在取消时间cancelled_at"):
        assert fetch_order(order_id)["cancelled_at"] is not None

@allure.epic("SUT Shop")
@allure.feature("订单")
@allure.story("取消订单-库存回滚")
@allure.title("取消订单后商品库存恢复到下单前")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.xfail(strict=True, reason="BUG-002：取消订单后库存不回滚")
def test_cancel_order_restores_stock_in_db(order_factory, token):
    with allure.step("获取下单前库存"):
        before = fetch_stock(PRODUCT_ID)

    with allure.step("创建订单"):
        resp = order_factory([{"product_id": PRODUCT_ID, "quantity": 1}])
        assert resp.status_code == 201, resp.text
        order_id = resp.json()["id"]

    with allure.step("调用取消订单接口"):
        helpers.cancel_order(token, order_id)

    with allure.step("校验库存恢复为下单前的值"):
        assert fetch_stock(PRODUCT_ID) == before

@allure.epic("SUT Shop")
@allure.feature("订单")
@allure.story("订单满减")
@allure.title("满足满减门槛，金额正确计算并落库")
@allure.severity(allure.severity_level.CRITICAL)
def test_full_reduction_persisted_in_db(order_factory):
    with allure.step("创建订单"):
        resp = order_factory([{"product_id": 8, "quantity": 2}])
        assert resp.status_code == 201, resp.text
        order = resp.json()
    with allure.step("校验接口返回金额契约"):
        assert order["total_amount"] == pytest.approx(378.00)
    with allure.step("检验订单落库状态和金额"):
        assert_order_in_db(order["id"], status="PENDING", total_cents=37800)
