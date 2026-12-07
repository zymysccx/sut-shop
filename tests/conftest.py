import pytest
import helpers


@pytest.fixture(scope="session")
def token():
    resp = helpers.login("alice", "alice123")
    assert resp.status_code == 200, resp.text      # setup 失败要立刻炸，别拖到用例里
    return resp.json()["access_token"]


@pytest.fixture
def created_order(token):
    product = helpers.cheap_product()
    resp = helpers.create_order(
        token, [{"product_id": product["id"], "quantity": 1}]
    )
    assert resp.status_code == 201, resp.text
    order = resp.json()
    yield order                                     # 交给用例
    helpers.cancel_order(token, order["id"])        # 用例结束（无论成败）都清理

@pytest.fixture
def order_factory(token):
    created=[]

    def _create(item):
        r=helpers.create_order(token,item)
        if r.status_code==201:
            created.append(r.json()['id'])
        return r

    yield _create

    for order_id in created:
        helpers.cancel_order(token,order_id)