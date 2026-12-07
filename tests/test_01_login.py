"""Stage 3-①：登录接口的用例。

一个用例 = 一个场景 + 一条断言主线。
命名用 test_<动作>_<条件>_<预期>，失败时一眼能看出哪里不对。
"""
import helpers


def test_login_success():
    resp = helpers.login("alice", "alice123")

    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"], "token 不能为空"
    assert body["expires_in"] > 0


def test_login_wrong_password():
    resp = helpers.login("alice", "wrong-password")

    assert resp.status_code == 401, resp.text
    assert "错误" in resp.json()["detail"]


def test_login_user_not_exist():
    resp = helpers.login("nobody", "whatever")

    assert resp.status_code == 401, resp.text


def test_login_empty_password():
    resp = helpers.login("alice", "")

    assert resp.status_code in (401, 422), resp.text


def test_login_missing_field():
    # 少传 password 字段：这是参数校验，不是业务错误，所以是 422
    import requests

    resp = requests.post(
        f"{helpers.BASE_URL}/api/auth/login", json={"username": "alice"}, timeout=5
    )

    assert resp.status_code == 422, resp.text
