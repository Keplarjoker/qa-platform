"""健康检查与环境自检：先确认服务活着，再谈业务用例。"""

from common.assertions import assert_json_key, assert_schema, assert_status


def test_health_returns_ok(client):
    resp = client.get("/api/health")
    assert_status(resp, 200)
    body = resp.json()
    assert_json_key(body, "status", "ok")
    assert_json_key(body, "uptime")
    elapsed = resp.elapsed.total_seconds()
    assert elapsed < 1.0, f"响应过慢：{elapsed:.2f}s，URL={resp.url}"


def test_unknown_path_returns_404(client):
    resp = client.get("/api/definitely-not-exists")
    assert_status(resp, 404)


def test_health_version_format(client):
    resp = client.get("/api/health")
    assert_status(resp, 200)
    body = resp.json()
    assert_schema(body, {"status": str, "uptime": int, "version": str})
    parts = body["version"].split(".")
    assert len(parts) == 3, f"版本号应为三段，实际：{body['version']}"
    assert all(p.isdigit() for p in parts), f"各段应为数字，实际：{body['version']}"
