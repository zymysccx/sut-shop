import requests
import sys

Base_URL='http://127.0.0.1:8000'

def main() -> int:
    # 1. 登录，拿 token
    r=requests.post(f'{Base_URL}/api/auth/login',
                    json={"username": "alice", "password": "alice123"},
                    )
    print('登录：',r.status_code)

    token=r.json()["access_token"]
    # 2.携带token令牌保持登录
    headers={'Authorization':f'Bearer {token}'}

    # 3.查看商品列表 size每页多少样商品
    r=requests.get(f'{Base_URL}/api/products',params={'size':20})
    products=r.json()['items']
    print('查看商品列表',r.status_code,products)

    target=next(p for p in products if p["stock"] >= 2 and p["price"] <= 50)
    print('挑中：{}，价格：{}，库存：{}'.format(target['name'],target['price'],target['stock']))

    #4.下单
    r=requests.post(f'{Base_URL}/api/orders',
                    headers=headers,
                    json={"items": [{"product_id": target['id'],"quantity": 2}]})
    print('创建订单：',r.status_code)
    order=r.json()

    # 5.断言：状态码、订单状态、金额
    assert r.status_code==201,r.text
    assert order['status']=='PENDING'
    assert order['total_amount']==round(target['price']*2,2),(order['total_amount'],target['price']*2)

    # 6.查订单详情
    r=requests.get(f"{Base_URL}/api/orders/{order['id']}",
                   headers=headers)
    print('查询订单',r.status_code)


    # 7.取消订单
    r=requests.post(f"{Base_URL}/api/orders/{order['id']}/cancel",
                    headers=headers)
    print('取消订单',r.status_code)
    assert r.json()['status']=="CANCELLED"

    return 0


if __name__ == "__main__":
    sys.exit(main())