"""健康检查与环境自检：先确认服务活着，再谈业务用例。

这两条用例是模板，照这个风格写你自己的用例：
- 一条用例只验证一个明确的点
- 断言失败时要能看出"哪里不对"
"""


from ntpath import isdir
from sys import version


def test_health_returns_ok(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200, f"健康检查失败：{resp.status_code} {resp.text[:200]}"
    elapsed = resp.elapsed.total_seconds()
    assert elapsed < 1.0, f"响应过慢{elapsed:.2f}秒,URL={resp.url}"
    # 假设超过1秒
    body = resp.json()
    assert body["status"] == "ok"
    assert isinstance(body["uptime"], int),f"uptime应该为整数，实际{type(body['uptime']).__name__}:{body['uptime']!r}"


def test_unknown_path_returns_404(client):
    resp = client.get("/api/definitely-not-exists")
    assert resp.status_code == 404, f"未知路径返回非404：实际返回{resp.status_code}，URL：{resp.url}"


def test_health_version_format(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert "version" in body,f"缺少version字段，实际字段：{list(body.keys())}"
    parts = body["version"].split(".")
    assert len(parts) == 3,f"版本号为三段，实际{body['version']}"
    assert all(p.isdigit() for p in parts),f"版本号段必须为纯数字字符串，实际{body['version']}"
