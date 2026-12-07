"""Stage 3-②：商品接口的用例。"""
import helpers


def test_list_products_default():
    resp = helpers.list_products()

    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["total"] >= 8
    assert body["page"] == 1
    assert len(body["items"]) > 0


def test_list_products_pagination():
    resp = helpers.list_products(page=1, size=3)

    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["size"] == 3
    assert len(body["items"]) == 3, "每页 3 条，返回的条数应该正好是 3"


def test_list_products_filter_by_category():
    resp = helpers.list_products(size=50, category="accessory")

    assert resp.status_code == 200, resp.text
    items = resp.json()["items"]
    assert items, "配件分类不应该为空"
    assert all(p["category"] == "accessory" for p in items)


def test_product_detail():
    first = helpers.list_products(size=1).json()["items"][0]

    resp = helpers.get_product(first["id"])

    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["id"] == first["id"]
    assert body["name"] == first["name"]


def test_product_not_found():
    resp = helpers.get_product(999999)

    assert resp.status_code == 404, resp.text
