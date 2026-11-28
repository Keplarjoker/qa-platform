"""健康检查与环境自检：先确认服务活着，再谈业务用例。

这两条用例是模板，照这个风格写你自己的用例：
- 一条用例只验证一个明确的点
- 断言失败时要能看出"哪里不对"
"""


def test_health_returns_ok(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200, f"健康检查失败：{resp.status_code} {resp.text[:200]}"
    body = resp.json()
    assert body["status"] == "ok"
    assert "uptime" in body


def test_unknown_path_returns_404(client):
    resp = client.get("/api/definitely-not-exists")
    assert resp.status_code == 404
