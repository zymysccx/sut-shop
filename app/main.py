from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from .db import Base, SessionLocal, engine
from .routers import auth, orders, products
from .seed import seed_if_empty


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_if_empty(db)
    yield


app = FastAPI(
    title="SUT Shop API",
    version="1.0.0",
    description=(
        "一个供测试练习使用的电商后端（被测系统）。\n\n"
        "**测试账号**：alice / alice123，bob / bob123\n\n"
        "登录后点右上角 Authorize 填入 token，即可调用订单相关接口。"
    ),
    lifespan=lifespan,
)

app.include_router(auth.router, prefix="/api")
app.include_router(products.router, prefix="/api")
app.include_router(orders.router, prefix="/api")


@app.get("/api/health", tags=["system"], summary="健康检查")
def health() -> dict:
    return {"status": "ok"}
