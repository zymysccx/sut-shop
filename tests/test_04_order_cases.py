from pathlib import Path
import pytest
import yaml
import allure

#校验接口返回

def load_cases():
    path = Path(__file__).parent / "data" / "orders.yaml"
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


CASES = load_cases()


def _marks(case):
    marks = []
    if case.get("smoke"):
        marks.append(pytest.mark.smoke)
    if case.get("destructive"):
        marks.append(pytest.mark.destructive)
    return marks


PARAMS = [pytest.param(c, id=c["id"], marks=_marks(c)) for c in CASES]


@allure.epic("SUT Shop")
@allure.feature("订单")
@allure.story("创建订单-接口契约")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.parametrize("case", PARAMS)
def test_create_order_cases(order_factory, case):
    allure.dynamic.title(f"创建订单契约校验：{case['id']}")

    with allure.step("检验接口契约"):
        """接口层：只验证 HTTP 契约。"""
        resp = order_factory(case["items"])
        assert resp.status_code == case["expected_status"], resp.text
        body = resp.json()

    with allure.step("检验返回内容"):
        if resp.status_code == 201:
            assert body["status"] == "PENDING"
            assert body["total_amount"] == pytest.approx(case["expected_total_cents"] / 100)
            assert len(body["items"]) == len(case["items"])
            for expected, actual in zip(case["items"], body["items"]):
                assert actual["product_id"] == expected["product_id"]
                assert actual["quantity"] == expected["quantity"]
        else:
            assert case["expected_detail"] in body["detail"]
