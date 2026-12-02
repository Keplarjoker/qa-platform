"""断言封装（核心模块，全部由你实现）。

为什么需要这一层：
1. 用例里出现的应该是"业务语义"，不是 resp.status_code == 200 这种技术细节；
2. 断言失败时输出必须能直接定位问题——期望什么、实际什么、响应体是什么；
3. 后续换 http 库、加统一埋点，只改这一处。

实现要求：任何一个函数失败时，报错信息里不要只出现 "assert 400 == 200"。
"""

import requests


def assert_status(resp: requests.Response, expected: int) -> None:
    """
    状态码断言。
    失败信息需包含：期望状态码、实际状态码、请求方法 + URL、响应体前 300 字符。
    TODO(任务2-①): 实现
    """

    actual = resp.status_code
    if actual != expected:
        raise AssertionError(
            f"状态码不对，期望{expected}，实际{actual}\n"
            f"请求：{resp.request.method} {resp.url}\n"
            f"响应：{resp.text[:300]}"
            )


def assert_json_key(payload: dict, key: str, expected=None) -> None:
    """
    校验 JSON 里存在某个 key；给了 expected 时同时校验取值。
    失败信息需包含：实际收到的全部 key 列表，便于发现"字段改名"。
    TODO(任务2-②): 实现
    """
    if key not in payload:
        raise AssertionError(
            f"缺少字段 {key!r},实际字段：{list(payload.keys())}"
            )
    if expected is not None and payload.get(key) != expected:
        raise AssertionError(
            f"字段 {key!r} 不对，期望{expected!r}，实际{payload.get(key)}"
            )










def assert_business_error(resp: requests.Response, status: int, detail_keyword: str) -> None:
    """
    业务异常断言：状态码 + detail 关键字同时命中才算通过。
    为什么不能只断言状态码：400/401 可能来自不同原因，测试必须确认"错在预期的地方"。
    TODO(任务2-③): 实现
    """
    try:
        body = resp.json()
    except ValueError:
        raise AssertionError(
            f"响应不是JSON，无法校验detail\n响应体前300字符：{resp.text[:300]}"
        )from None

    detail = str(body.get("detail", ""))
    if detail_keyword not in detail:
        raise AssertionError(
            f"错误原因不符：期望detail含{detail_keyword!r}"
            f"实际detail：{detail!r}"
            f"完整响应：{body}\n"
            f"请求：{resp.request.method} {resp.url}"
        )


def assert_schema(payload: dict, schema: dict) -> None:
    """
    量结构校验：schema 形如 {"id": int, "items": list}，只校验类型不校验值。
    TODO(任务2-④ 进阶): 实现；写完思考"为什么这里不引入 jsonschema 库"
    """
    for key,typ in schema.items():
        if key not in payload:
            raise AssertionError(
                f"缺少字段 {key!r},实际字段：{list(payload.keys())}"
                )
        actual = payload[key]
        if typ is int and isinstance(actual, bool):
            raise AssertionError(
                f"字段 {key!r} 类型不符：期望 int，实际 bool（值 {actual!r}）"
                )
        if not isinstance(actual, typ):
            raise AssertionError(
                f"字段 {key!r} 类型不符：期望 {typ.__name__}，实际 {type(actual).__name__}（值 {actual!r}"
                )
