# 任务卡

按顺序做，每个任务完成后跑一次 `pytest -v`，确保没把已通过的用例弄坏。

---

## 任务 1：请求封装（common/client.py）

**目标**：让用例里只写业务，不写登录和鉴权。

**要做**
1. `request()` 里自动注入 token（存在 `self.token` 时加 `Authorization: Bearer ...`）
2. GET 请求失败重试（5xx 或连接异常，最多 2 次，退避 0.3s / 0.6s）

**验收**
- 不传 headers 调用 `client.post("/api/orders", ...)`，请求头里出现 Bearer token
- 重试逻辑不影响非幂等请求（POST 只发一次）

**面试会问**
- 为什么只给 GET 加重试？POST 重试会有什么后果？
- 超时时间设 10 秒的依据是什么？如果接口 95 分位是 300ms 呢？

---

## 任务 2：断言封装（common/assertions.py）

**目标**：断言失败时，报错信息能直接定位问题，而不是 `assert 400 == 200`。

**要做**
1. `assert_status`：期望、实际、请求方法、URL、响应体片段
2. `assert_json_key`：key 不存在时输出实际全部 key
3. `assert_business_error`：状态码 + detail 关键字双条件
4. `assert_schema`（进阶）：只校验类型

**验收**
- 故意传错期望值，看报错信息是否包含四项关键信息
- 用 `assert_business_error` 分别验证"库存不足"和"订单已取消"，两者不会互相误判

**面试会问**
- 断言为什么不能写在用例里、要单独抽一层？
- 接口返回 200 但业务 code 是 500，这种情况你怎么断言？

---

## 任务 3：夹具设计（conftest.py）

**目标**：测试会话只登录一次，用例之间互不污染，任意顺序都能跑。

**要做**
1. `token`（session 级）：登录一次，失败时给出明确提示
2. `auth_client`（session 级）：带 token 的新客户端实例，不污染 `client`
3. `restore_env`（function 级，yield）：改密码 / 取消订单后恢复现场

**验收**
- 连续跑两遍 `pytest`，结果完全一致
- 打乱用例顺序（`pytest -p no:randomly` 或手动调整）仍全绿
- 删掉 `restore_env` 后，第二遍跑会出现失败 —— 这就是"现场污染"的证据

**面试会问**
- session 和 function 作用域怎么选？
- fixture 之间能互相依赖吗？yield 之后抛异常会怎样？

---

## 任务 4：用例实现（tests/test_auth.py、test_order.py）

**目标**：把清单里的约 25 条用例写完，每条只验证一个点。

**验收**
- 全部通过，且每条失败时能看出是哪个断言
- 订单用例必须包含"取消后库存回滚"这条

**面试会问**
- 你怎么设计这组用例的覆盖？(答：功能 / 异常 / 边界 / 状态流转 四类)
- 如果只给你 30 分钟测这个系统，你先测哪几条？为什么？

---

## 任务 5：报告与数据驱动（进阶）

**要做**
1. 接入 `allure-pytest`，用例加 `@allure.title` / `@allure.story`
2. 把登录参数化数据抽到 `data/login_cases.yaml`，用 `@pytest.mark.parametrize` 读取

**验收**
- `allure serve allure-results`（需 JDK，已装）能看到分模块的报告
- YAML 里加一条数据，不改代码就能多跑一条用例
