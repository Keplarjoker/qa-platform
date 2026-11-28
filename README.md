# qa-platform
![CI](https://github.com/Keplarjoker/qa-platform/actions/workflows/ci.yml/badge.svg)

接口自动化测试平台（实习简历项目）。基于 pytest + requests 的分层接口测试框架，
配套一个自建的被测系统（FastAPI）与 Docker 化运行环境。

## 为什么要有被测系统

绝大多数人做测试项目是"拿一个公开接口随便测"，问题在于：接口不可控，异常场景造不出来，
也讲不清"你的框架如何应对服务端异常"。这里的被测系统是自己写的，故意保留了
库存不足、重复取消、token 失效、参数非法等边界，用来验证框架的异常断言能力。

## 架构

```mermaid
flowchart LR
    subgraph Host["宿主机"]
        T["pytest 用例层<br/>tests/"]
        F["框架层<br/>common/ + conftest.py"]
        T --> F
    end
    subgraph Docker["Docker 容器 qa-demo-api:8000"]
        A["FastAPI 被测系统<br/>app/"]
        S[("SQLite")]
        A --> S
    end
    F -- "HTTP :8000" --> A
    CI["GitHub Actions"] -.->|"构建 + 起服务 + 回归"| Docker
```

## 目录

```
├── app/                   被测系统（FastAPI + SQLite，非你的作品，是靶子）
├── common/                框架层
│   ├── config.py          配置加载（已完成）
│   ├── logger.py          日志（已完成）
│   ├── client.py          请求封装（部分 TODO）
│   └── assertions.py      断言封装（全部 TODO，核心）
├── tests/                 用例层
│   ├── test_health.py     环境自检（已完成，可跑）
│   ├── test_auth.py       登录与用户（用例清单，待实现）
│   └── test_order.py      商品与订单（用例清单，待实现）
├── conftest.py            夹具（部分 TODO，核心）
├── Dockerfile             被测系统镜像
├── docker-compose.yml     一键起服务
└── .github/workflows/      CI：构建 → 起服务 → 回归 → 传报告
```

## 快速开始

```bash
### 1. 启动被测服务

```bash
docker compose up -d --build
docker compose ps            # 等 api 状态变成 healthy，一般 20 秒内
docker compose logs -f api   # 起不来时看这个

# 2. 测试环境
python -m venv .venv         # 已有 .venv 就跳过这行
source .venv/Scripts/activate
pip install -r requirements.txt
cp .env.example .env

# 3. 跑测试
python -m pytest -v
```

预期：`tests/test_health.py` 两条用例通过；`tests/test_auth.py` 与 `tests/test_order.py` 目前是待实现的用例清单，采集结果为 0 collected。

接口文档：服务启动后访问 [http://localhost:8000/docs]

## 完成度

| 模块 | 状态 |
| --- | --- |
| 被测系统 8 个接口 | ✅ 已完成 |
| Docker 化 + 健康检查 | ✅ 已完成 |
| CI 流水线 | ✅ 已完成 |
| 配置 / 日志 / 环境自检 | ✅ 已完成 |
| 请求封装（token 注入、重试） | ⬜ 待实现 |
| 断言封装 | ⬜ 待实现 |
| 夹具（token / auth_client / 现场恢复） | ⬜ 待实现 |
| 登录与订单用例（约 25 条） | ⬜ 待实现 |
| Allure 报告接入 | ⬜ 待实现 |

任务拆解见 `docs/TASKS.md`。
