"""被测系统（靶场）：一个带鉴权、库存、订单状态流转的最小电商 API。

面试时可以直接说："这是我的被测系统，我故意留了库存不足、重复取消、
参数非法这几类边界，用来验证测试框架的异常断言能力。"
"""
import secrets
import time
from contextlib import closing

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from app.db import get_conn, init_db

app = FastAPI(title="QA Demo API", version="1.0.0", description="软件测试实习项目 · 被测服务")

TOKEN_TTL = 3600
START_TS = time.time()

init_db()


# ---------- 请求模型 ----------
class LoginIn(BaseModel):
    username: str = Field(min_length=3, max_length=20)
    password: str = Field(min_length=6, max_length=32)


class ChangePasswordIn(BaseModel):
    old_password: str = Field(min_length=6, max_length=32)
    new_password: str = Field(min_length=6, max_length=32)


class OrderIn(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0, le=10)


# ---------- 鉴权 ----------
def current_user_id(authorization: str | None) -> int:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="缺少或非法的 Authorization 头")
    token = authorization.split(" ", 1)[1].strip()
    now = time.time()
    with closing(get_conn()) as conn:
        row = conn.execute("SELECT user_id, created FROM tokens WHERE token = ?", (token,)).fetchone()
        if row is None or now - row["created"] > TOKEN_TTL:
            raise HTTPException(status_code=401, detail="token 无效或已过期")
        return int(row["user_id"])


# ---------- 接口 ----------
@app.get("/api/health", tags=["基础"])
def health():
    return {"status": "ok", "uptime": int(time.time() - START_TS), "version": app.version}


@app.post("/api/login", tags=["鉴权"])
def login(payload: LoginIn):
    with closing(get_conn()) as conn:
        user = conn.execute(
            "SELECT id, password, nickname FROM users WHERE username = ?", (payload.username,)
        ).fetchone()
        if user is None or user["password"] != payload.password:
            raise HTTPException(status_code=401, detail="用户名或密码错误")
        token = secrets.token_urlsafe(24)
        conn.execute(
            "INSERT INTO tokens (token, user_id, created) VALUES (?, ?, ?)",
            (token, user["id"], time.time()),
        )
        conn.commit()
    return {"token": token, "expires_in": TOKEN_TTL, "nickname": user["nickname"]}


@app.get("/api/users/me", tags=["用户"])
def users_me(authorization: str | None = Header(default=None)):
    user_id = current_user_id(authorization)
    with closing(get_conn()) as conn:
        row = conn.execute("SELECT id, username, nickname FROM users WHERE id = ?", (user_id,)).fetchone()
    return {"id": row["id"], "username": row["username"], "nickname": row["nickname"]}


@app.post("/api/users/change-password", tags=["用户"])
def change_password(payload: ChangePasswordIn, authorization: str | None = Header(default=None)):
    user_id = current_user_id(authorization)
    with closing(get_conn()) as conn:
        row = conn.execute("SELECT password FROM users WHERE id = ?", (user_id,)).fetchone()
        if row["password"] != payload.old_password:
            raise HTTPException(status_code=400, detail="原密码不正确")
        if payload.old_password == payload.new_password:
            raise HTTPException(status_code=400, detail="新密码不能与原密码相同")
        conn.execute("UPDATE users SET password = ? WHERE id = ?", (payload.new_password, user_id))
        conn.execute("DELETE FROM tokens WHERE user_id = ?", (user_id,))  # 改密后旧 token 全部失效
        conn.commit()
    return {"message": "密码已修改，请重新登录"}


@app.get("/api/products", tags=["商品"])
def list_products():
    with closing(get_conn()) as conn:
        rows = conn.execute("SELECT id, name, price, stock FROM products ORDER BY id").fetchall()
    return {"total": len(rows), "items": [dict(r) for r in rows]}


@app.post("/api/orders", status_code=201, tags=["订单"])
def create_order(payload: OrderIn, authorization: str | None = Header(default=None)):
    user_id = current_user_id(authorization)
    with closing(get_conn()) as conn:
        product = conn.execute("SELECT * FROM products WHERE id = ?", (payload.product_id,)).fetchone()
        if product is None:
            raise HTTPException(status_code=404, detail="商品不存在")
        if product["stock"] < payload.quantity:
            raise HTTPException(status_code=400, detail=f"库存不足，当前库存 {product['stock']}")
        amount = round(product["price"] * payload.quantity, 2)
        conn.execute("UPDATE products SET stock = stock - ? WHERE id = ?", (payload.quantity, payload.product_id))
        cur = conn.execute(
            "INSERT INTO orders (user_id, product_id, quantity, amount, status) VALUES (?, ?, ?, ?, 'CREATED')",
            (user_id, payload.product_id, payload.quantity, amount),
        )
        conn.commit()
        order_id = cur.lastrowid
    return {"id": order_id, "product_id": payload.product_id, "quantity": payload.quantity,
            "amount": amount, "status": "CREATED"}


@app.get("/api/orders/{order_id}", tags=["订单"])
def get_order(order_id: int, authorization: str | None = Header(default=None)):
    user_id = current_user_id(authorization)
    with closing(get_conn()) as conn:
        row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="订单不存在")
    if int(row["user_id"]) != user_id:
        raise HTTPException(status_code=403, detail="无权访问他人订单")
    return dict(row)


@app.post("/api/orders/{order_id}/cancel", tags=["订单"])
def cancel_order(order_id: int, authorization: str | None = Header(default=None)):
    user_id = current_user_id(authorization)
    with closing(get_conn()) as conn:
        row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="订单不存在")
        if int(row["user_id"]) != user_id:
            raise HTTPException(status_code=403, detail="无权操作他人订单")
        if row["status"] == "CANCELLED":
            raise HTTPException(status_code=409, detail="订单已取消，不能重复取消")
        conn.execute("UPDATE orders SET status = 'CANCELLED' WHERE id = ?", (order_id,))
        conn.execute("UPDATE products SET stock = stock + ? WHERE id = ?", (row["quantity"], row["product_id"]))
        conn.commit()
    return {"id": order_id, "status": "CANCELLED"}
