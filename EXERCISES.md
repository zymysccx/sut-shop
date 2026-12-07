# 练习路线（按顺序做，不要跳）

三条原则：

1. **每个 Stage 结束时，必须有一个能跑的东西**。跑不起来就是没做完，不要往下走。
2. **先跑通，再优化**。不要一开始就设计完美框架。
3. **卡住了，退半步**。不是"回去把课看完"，而是"把上一步再写一遍"。

预计总时长：10 天左右（每天 4–6 小时）。做不完可以拉长，但顺序不要变。

---

## Stage 0 · 把服务跑起来（30 分钟）

**目标**：浏览器能打开 `http://127.0.0.1:8000/docs`。

- 建 venv、装依赖、`uvicorn app.main:app --reload --port 8000`
- 打开 `/docs`，找到 `/api/health`，点 "Try it out" → "Execute"，看到 200

**验收**：`/api/health` 返回 `{"status":"ok"}`。

**常见坑**：端口被占用 → 换 `--port 8001`；`ModuleNotFoundError` → 检查是否在 `sut-shop` 目录下、venv 是否激活。

---

## Stage 1 · 用 Swagger 手点一遍（1 小时）

**目标**：不写代码，先把"一条业务链路"走通，理解接口长什么样。

1. `POST /api/auth/login` 用 alice 登录，复制 `access_token`
2. 点右上角 **Authorize**，填入 token
3. `GET /api/products` 看商品列表，记下几个 id 和价格
4. `POST /api/orders` 下单：`{"items":[{"product_id":3,"quantity":2}]}`
5. `GET /api/orders` 看自己的订单
6. `POST /api/orders/{id}/cancel` 取消它

**验收**：能用自己的话说出"一次下单"经过了哪些接口、每步返回什么。

**这一步的意义**：后面的自动化，就是把你现在手点的动作翻译成代码。手都点不明白，代码一定写不明白。

---

## Stage 2 · 用 requests 写一条链路（半天）

**目标**：一个 `main.py` 脚本，不涉及 pytest。

```python
# 伪代码，自己写
1. POST /api/auth/login  → 拿 token
2. GET  /api/products    → 取第一个有库存的商品
3. POST /api/orders      → 下单 2 件
4. 断言：状态码 201、订单状态 PENDING、total_amount 等于 单价×2
5. GET  /api/orders/{id} → 断言能查到
6. POST /api/orders/{id}/cancel → 断言状态变 CANCELLED
```

**学什么**：`requests` 的 `post/get`、`json=`、`headers=`、`params=`、`resp.json()`、`resp.status_code`。

**验收**：`python main.py` 能从头跑到尾，中途失败会 `print` 出哪一步错了。

---

## Stage 3 · 改造成 pytest 用例（1 天）

**目标**：把 Stage 2 的脚本拆成 15 个独立用例。

- 每个用例一个 `def test_xxx():`，用 `assert`
- 覆盖：登录成功/失败、商品列表/详情/不存在、下单成功/库存不足/商品不存在、订单列表、订单详情、取消成功/重复取消
- 用 `pytest.mark.parametrize` 把"登录失败"的多种情况（密码错、用户不存在、空密码）合成一个用例

**学什么**：`pytest` 基础、`assert`、`pytest.raises`（如果需要）。

**验收**：`pytest -v` 能看到 15 个用例，且**故意改坏一个断言会红**。

**关键认知**：用例之间不能互相依赖。A 用例失败不能导致 B 用例失败。

---

## Stage 4 · 用 fixture 做复用和清理（1 天）

**目标**：消灭重复代码。

- `conftest.py` 里写 `session` 级别的 `token` fixture（整个测试只登录一次）
- 写 `auth_headers` fixture
- 写 `created_order` fixture：下单后 yield 订单，用完自动取消（**测试数据自己清理**）
- 用 `pytest.ini` 配置 `testpaths`、`addopts`

**学什么**：`fixture` 的 `scope`（function/session）、`yield` 清理、`conftest.py` 的作用范围。

**验收**：连续跑两遍 `pytest`，两遍都全绿（说明数据清理生效了）。

---

## Stage 5 · 参数化 + 数据驱动（1 天）

**目标**：用例数据和代码分离。

- 建 `data/orders.yaml`，写 5 组下单场景（正常、边界数量 1、数量 99、库存不足、商品不存在）
- 用例从 yaml 读数据，`@pytest.mark.parametrize` 驱动
- 加 `pytest.ini` 的 marker：`@pytest.mark.smoke`

**学什么**：`yaml`、`parametrize` 的 `ids`、`marker` 的用法（`pytest -m smoke`）。

**验收**：`pytest -m smoke` 只跑冒烟用例；改 yaml 不用改代码。

---

## Stage 6 · 断言分层 + 数据库断言（1 天）

**目标**：不只断言 HTTP 响应，还要断言数据库。

- `utils/db.py`：用 `sqlite3` 直接连 `shop.db` 查数据
- 下单后查 `orders` 表：`total_cents` 对不对、`status` 是不是 PENDING
- 查 `order_items` 表：数量、单价对不对
- 查 `products` 表：库存有没有扣对
- 封装 `assert_order_in_db(order_id, expected_status, expected_total_cents)`

**学什么**：`sqlite3` 基本用法、SQL 的 `where`/`select`。

**验收**：至少 3 个用例里有"响应断言 + 数据库断言"两层。

**为什么重要**：接口返回对，不代表数据库对。测开和点点点的分水岭就在这里。

---

## Stage 7 · Allure 报告（半天）

**目标**：`pytest --alluredir=report` 能生成带步骤的可视化报告。

- 装 `allure-pytest`
- 用例加 `@allure.title`、`@allure.step`、`@allure.severity`
- 失败用例自动附上请求/响应日志

**学什么**：`allure` 装饰器、`pytest` 的 `--alluredir`。

**验收**：报告里能清楚看到"哪一步失败了、请求和响应是什么"。

---

## Stage 8 · GitHub Actions 自动跑（半天）

**目标**：push 代码后自动跑测试。

- `.github/workflows/test.yml`：装 Python → 装依赖 → 起服务（`uvicorn ... &` 或 `nohup`）→ `pytest`
- README 加 CI badge

**学什么**：GitHub Actions 基本语法、`services`/后台进程。

**验收**：改坏一个断言，push 后 CI 变红；改回来变绿。

---

## Stage 9 · Docker 化（1 天）

**为什么放最后**：Docker 解决的是"环境一致性"和"部署"，不是"会不会测试"。你现在最缺的是测试能力，不是部署能力。等测试写顺了再学，一天就够。

**目标**：`docker compose up` 一条命令起服务 + 跑测试。

- `Dockerfile`：`python:3.11-slim` + 装依赖 + `uvicorn`
- `docker-compose.yml`：一个 `app` 服务，一个 `tests` 服务
- 测试用 `http://app:8000` 访问

**学什么**：`Dockerfile` 的 `FROM/RUN/COPY/CMD`、`docker build`、`docker compose up`、容器间用服务名通信。

**验收**：本地不装 Python 也能通过 compose 跑通全部用例。

---

## Stage 10 · 进阶（可选，秋招加分）

按兴趣挑 1–2 个：

- **越权测试**：用 bob 的 token 去取消 alice 的订单，看会不会 403/404（这个系统的 cancel 接口有惊喜）
- **并发测试**：`pytest-xdist` 并行跑；或 `ThreadPoolExecutor` 同时下 10 单，看库存会不会超卖
- **性能入门**：`locust` 给 `/api/products` 压 100 并发，看 P95 延迟
- **AI 用例生成**：把 `/openapi.json` 喂给大模型，让它生成用例，你人工校验后回填——这就是"AI 测开"

---

## 做完之后你手上应该有什么

1. 一个能跑的接口自动化框架（分层 + 数据驱动 + 报告 + CI）
2. 一份测试用例设计表（登录/下单/取消 各 15 条）
3. 3 个找到的 bug + 定位过程
4. 一段能讲 3 分钟的"我的测试框架是怎么设计的"

这四样，就是你简历上"项目经历"的全部素材。
