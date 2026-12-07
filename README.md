# SUT Shop API —— 你的被测系统

[![tests](https://github.com/zymysccx/sut-shop/actions/workflows/test.yml/badge.svg)](https://github.com/zymysccx/sut-shop/actions/workflows/test.yml)

一个用 FastAPI + SQLite 写的迷你电商后端，专门给你练接口测试用的。
它不是一个"教学项目"，而是一个**靶子**：你不需要读懂它每一行，你只需要会调它、会测它、会发现它的毛病。

> 里面**故意埋了 3 个 bug**，用来练"发现缺陷"。先别看 `BUGS.md`，自己测出来再去对答案。

## 目录结构

```
sut-shop/
├─ app/
│  ├─ main.py          # 入口，注册路由
│  ├─ db.py            # 数据库连接（SQLite，文件 shop.db）
│  ├─ models.py        # 4 张表：users / products / orders / order_items
│  ├─ schemas.py       # 请求/响应的数据结构
│  ├─ security.py      # 密码哈希 + token 签发/校验
│  ├─ seed.py          # 初始化测试数据
│  ├─ deps.py          # 登录校验依赖
│  └─ routers/         # auth / products / orders 三组接口
├─ requirements.txt
├─ requirements-dev.txt # 测试侧依赖：pytest / requests / pyyaml / allure
├─ examples/
│  └─ hello_requests.py # Stage 2 的起点示例，先跑通它
├─ EXERCISES.md        # 练习路线（按顺序做）
└─ BUGS.md             # 3 个 bug 的答案，测完再看
```

## 怎么跑（Windows）

需要 Python 3.10+（推荐 3.11）。

```powershell
cd sut-shop
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000
```

看到 `Uvicorn running on http://127.0.0.1:8000` 就成了。

- Swagger 文档：<http://127.0.0.1:8000/docs>
- 健康检查：<http://127.0.0.1:8000/api/health>

**重置数据**：停掉服务，删掉 `sut-shop/shop.db`，再启动即可。

**先跑一下示例**（另开一个终端，venv 已激活）：

```powershell
python examples/hello_requests.py
```

能看到 `链路跑通 ✅` 就说明服务、requests、业务链路都通了。然后打开 `EXERCISES.md` 从 Stage 0 开始。

## 测试账号

| 用户名 | 密码 |
|---|---|
| alice | alice123 |
| bob | bob123 |

登录返回 `access_token`，之后所有订单接口都要带请求头：

```
Authorization: Bearer <access_token>
```

## 接口清单

| 方法 | 路径 | 说明 | 需要登录 |
|---|---|---|---|
| GET | `/api/health` | 健康检查 | 否 |
| POST | `/api/auth/login` | 登录拿 token | 否 |
| GET | `/api/products` | 商品列表（分页/分类/搜索） | 否 |
| GET | `/api/products/{id}` | 商品详情 | 否 |
| POST | `/api/orders` | 创建订单 | 是 |
| GET | `/api/orders` | 我的订单列表 | 是 |
| GET | `/api/orders/{id}` | 订单详情 | 是 |
| POST | `/api/orders/{id}/pay` | 支付订单 | 是 |
| POST | `/api/orders/{id}/cancel` | 取消订单 | 是 |

### 业务规则（写用例时要用）

- 下单会**扣库存**；库存不足返回 400；商品不存在返回 404。
- 订单金额 = 单价 × 数量之和；**满 200 元减 20 元**。
- 订单状态流转：`PENDING → PAID`，`PENDING → CANCELLED`；已支付/已取消不能再改。
- 只能看自己的订单；别人的订单返回 404。
- 金额内部用「分」存整数，接口返回「元」（float）。

### 初始数据里的几个"坑点"（故意留的边界）

| 商品 | 价格 | 库存 | 用途 |
|---|---|---|---|
| 降噪耳机 | 899.00 | **0** | 测"库存不足" |
| 笔记本支架 | 101.00 | **1** | 测"只够买 1 件" |
| 无线鼠标 | 99.00 | 50 | 99 + 101 = **200.00**，测满减边界 |
| 移动电源 | 199.00 | 20 | 单件 199，测"差 1 元不到门槛" |

## 下一步

打开 [EXERCISES.md](EXERCISES.md)，从 Stage 0 开始。**每个 Stage 都要有能跑的东西，不要跳。**
