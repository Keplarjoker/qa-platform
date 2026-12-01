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

        if self.token:
            headers.setdefault("Authorization", f"Bearer {self.token}")

        attempts = 2 if method.upper() == "GET" else 0

        for attempt in range(attempts + 1):
            try:
                started = time.perf_counter()
                resp = self.session.request(method, url, headers=headers, **kwargs)
                cost = (time.perf_counter() - started) * 1000
            except requests.ConnectionError:
                if attempt < attempts:
                    delay = 0.3 * (2 ** attempt)
                    log.warning(
                        "%-6s %-32s 连接失败，%.1fs 后重试（%s/%s）",
                        method.upper(), path, delay, attempt + 1, attempts,
                    )
                    time.sleep(delay)
                    continue
                log.error(
                    "%-6s %-32s 连接失败，重试 %s 次后放弃",
                    method.upper(), path, attempts,
                )
                raise

            log.info(
                "%-6s %-32s -> %s  %.0fms",
                method.upper(), path, resp.status_code, cost,
            )

            if resp.status_code >= 500 and attempt < attempts:
                delay = 0.3 * (2 ** attempt)
                log.warning(
                    "%-6s %-32s -> %s，%.1fs 后重试（%s/%s）",
                    method.upper(), path, resp.status_code, delay, attempt + 1, attempts,
                )
                time.sleep(delay)
                continue

            return resp
    

    def get(self, path: str, **kwargs) -> requests.Response:
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs) -> requests.Response:
        return self.request("POST", path, **kwargs)

    def put(self, path: str, **kwargs) -> requests.Response:
        return self.request("PUT", path, **kwargs)

    def delete(self, path: str, **kwargs) -> requests.Response:
        return self.request("DELETE", path, **kwargs)
