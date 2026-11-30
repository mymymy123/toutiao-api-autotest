# 头条后端接口自动化测试框架

针对黑马掘金头条项目（FastAPI + SQLAlchemy async + MySQL + Redis）搭的接口自动化项目，技术栈 **pytest + requests + pymysql +allure**。

---

## 一、目录结构

    toutiao_api_test/
    ├── config/
    │   └── settings.py           # 全局配置：BASE_URL、超时、数据库、日志、allure 目录（全部支持环境变量覆盖）
    ├── common/
    │   ├── client.py             # ApiClient：封装 requests.Session、token 注入、日志、allure 附件
    │   ├── assertor.py           # 统一断言：HTTP 状态码 / 业务码 / message / data 字段
    │   ├── logger.py             # 控制台 INFO + 文件 DEBUG（log/api_test.log）
    │   └── db_cleaner.py         # 可选：用 pymysql 清理测试用户、历史数据
    ├── api/                      # 接口层，一个模块对应后端一个 router
    │   ├── base_api.py
    │   ├── user_api.py           # /api/user/*
    │   ├── news_api.py           # /api/news/*
    │   ├── favorite_api.py       # /api/favorite/*
    │   └── history_api.py        # /api/history/*
    ├── data/
    │   └── payloads.py           # 测试数据生成（随机用户名等）
    ├── testcases/
    │   ├── test_00_smoke.py      # 服务连通性、openapi 路由完整性
    │   ├── test_user.py          # 注册 / 登录 / 用户信息 / 更新资料 / 改密
    │   ├── test_news.py          # 分类 / 列表 / 详情
    │   ├── test_favorite.py      # 收藏状态 / 增删 / 列表 / 清空
    │   └── test_history.py       # 历史增删 / 列表 / 清空
    ├── conftest.py               # 全局 fixture：健康检查、测试账号、公共新闻数据、数据清理
    ├── pytest.ini                # pytest 配置与 marker 定义
    ├── run.py                    # 一键执行 + 生成 allure 报告
    ├── requirements.txt
    └── log/                      # 运行日志（自动创建）

分层职责：**用例只写业务断言**，请求细节在 api 层，日志/附件在 common 层。
