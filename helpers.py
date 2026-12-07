"""HTTP 层的薄封装：所有 requests 调用集中在这里。

这样测试文件里就只剩「准备数据 → 发请求 → 断言」，读起来像一条条用例，
而不是一堆 _request("get",...) 的细节。

改端口/环境时，只要设置环境变量 SUT_BASE_URL，不用改代码：
    $env:SUT_BASE_URL = "http://127.0.0.1:8001"
"""
from __future__ import annotations

import os

import requests
from utils.allure_attach import  attach_response

BASE_URL = os.getenv("SUT_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
TIMEOUT = 5

DEFAULT_USER = ("alice", "alice123")
SECOND_USER = ("bob", "bob123")

def _request(method:str,url:str,**kwargs):
    r=requests.request(method,url,timeout=TIMEOUT,**kwargs)
    attach_response(r)
    return r


# ---------- 登录 ----------

def login(username: str = DEFAULT_USER[0], password: str = DEFAULT_USER[1]):
    return _request("post",
        f"{BASE_URL}/api/auth/login",
        json={"username": username, "password": password},
    )


def token_of(username: str = DEFAULT_USER[0], password: str = DEFAULT_USER[1]) -> str:
    """登录并返回 token；登录失败直接抛异常，省得后面莫名其妙地 401。"""
    resp = login(username, password)
    assert resp.status_code == 200, f"登录失败: {resp.status_code} {resp.text}"
    return resp.json()["access_token"]


def auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


# ---------- 商品 ----------

def list_products(size: int = 20, page: int = 1, **filters):
    return _request("get",
        f"{BASE_URL}/api/products",
        params={"size": size, "page": page, **filters},
    )


def get_product(product_id: int):
    return _request("get",f"{BASE_URL}/api/products/{product_id}")


# ---------- 订单 ----------

def create_order(token: str, items: list):
    return _request("post",
        f"{BASE_URL}/api/orders",
        headers=auth(token),
        json={"items": items},
    )


def list_orders(token: str):
    return _request("get",f"{BASE_URL}/api/orders", headers=auth(token))


def get_order(token: str, order_id: int):
    return _request("get",
        f"{BASE_URL}/api/orders/{order_id}", headers=auth(token)
    )


def pay_order(token: str, order_id: int):
    return _request("post",
        f"{BASE_URL}/api/orders/{order_id}/pay", headers=auth(token)
    )


def cancel_order(token: str, order_id: int):
    return _request("post",
        f"{BASE_URL}/api/orders/{order_id}/cancel", headers=auth(token)
    )


# ---------- 给用例用的数据挑选 ----------

def cheap_product(size: int = 20) -> dict:
    """挑一个便宜且有库存的商品，下单用例用它，避免触发满减。"""
    items = list_products(size=size).json()["items"]
    return next(p for p in items if p["price"] <= 50 and p["stock"] >= 2)


def out_of_stock_product(size: int = 20) -> dict:
    """挑一个库存为 0 的商品。"""
    items = list_products(size=size).json()["items"]
    return next(p for p in items if p["stock"] == 0)
