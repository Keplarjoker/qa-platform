"""HTTP 客户端封装：统一 base_url、超时和日志，避免每条用例自己拼 URL。

【分工】文件里标注 TODO 的部分由你实现，写完跑通再对照面试追问清单。
"""
import time

import requests

from common.config import TIMEOUT
from common.logger import log


class ApiClient:
    def __init__(self, base_url: str, timeout: int = TIMEOUT):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.token: str | None = None

    def request(self, method: str, path: str, **kwargs) -> requests.Response:
        url = f"{self.base_url}{path}"
        kwargs.setdefault("timeout", self.timeout)
        headers = dict(kwargs.pop("headers", None) or {})

        # TODO(任务1-①): 如果 self.token 存在，自动加上 Authorization: Bearer <token>
        #   提示：用 headers.setdefault，别覆盖调用方显式传入的头

        started = time.perf_counter()
        resp = self.session.request(method, url, headers=headers, **kwargs)
        cost = (time.perf_counter() - started) * 1000
        log.info("%-6s %-32s -> %s  %.0fms", method.upper(), path, resp.status_code, cost)

        # TODO(任务1-②): 只对 GET 做失败重试（5xx / 连接异常），最多 2 次，间隔 0.3s 递增
        #   提示：手动加循环比直接用 urllib3.Retry 更好讲，面试官会问"为什么要区分 GET/POST"
        return resp

    def get(self, path: str, **kwargs) -> requests.Response:
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs) -> requests.Response:
        return self.request("POST", path, **kwargs)

    def put(self, path: str, **kwargs) -> requests.Response:
        return self.request("PUT", path, **kwargs)

    def delete(self, path: str, **kwargs) -> requests.Response:
        return self.request("DELETE", path, **kwargs)
