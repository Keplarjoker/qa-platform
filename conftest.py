"""pytest 全局夹具（核心文件，todo 部分由你实现）。

fixture 的关键不是"能跑"，而是作用域选得对：
- session：整个测试过程只建一次（登录、client、数据库连接）
- function：每条用例独立（会被修改的数据、需要清理的现场）
作用域选错的两个典型后果：用例之间互相污染、跑一遍要几十秒。
"""

import pytest

from common.client import ApiClient
from common.config import BASE_URL


@pytest.fixture(scope="session")
def base_url() -> str:
    return BASE_URL


@pytest.fixture(scope="session")
def client(base_url) -> ApiClient:
    """不带登录态的原始客户端。"""
    return ApiClient(base_url)


# ============ 以下三个夹具由你实现 ============
# TODO(任务3-①): session 级 token 夹具
#   要求：整个测试会话只登录一次；返回 token 字符串；
#   思考：如果登录失败，后续所有用例会报什么错？要不要在这里主动 fail 并给出清晰提示？

# TODO(任务3-②): auth_client 夹具
#   要求：返回一个已带 token 的 ApiClient；
#   坑点：如果直接改 session 级 client 的 token，会污染其他用例。
#        应该新建实例，还是用 copy？两种做法各有什么代价？

# TODO(任务3-③): 环境恢复夹具（function 级，yield）
#   要求：任何修改了服务端数据的用例（改密码、取消订单）执行完后，把现场复原，
#        保证用例可以任意顺序、任意次数重复执行。
#   思考：为什么"能重复跑"比"能跑通"更重要？
