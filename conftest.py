# -*- coding: utf-8 -*-
"""pytest 全局配置与公共 fixture。

三个设计原则：
1. 每个用例用随机用户名注册全新用户，避免撞 user.username 唯一索引，也让用例之间互不影响。
2. 需要登录的接口统一走 auth_api / user 两个 fixture 拿 token，不在用例里手写请求头。
3. session 结束时用 pymysql 清掉本次创建的测试用户；没装 pymysql 就跳过清理，不影响执行。
"""
import os
import sys

import allure
import pytest

from api.news_api import NewsApi
from api.user_api import UserApi
from common import db_cleaner
from common.client import ApiClient
from common.logger import get_logger
from config.settings import settings
from data.payloads import unique_username

log = get_logger("conftest")

# 本次运行创建的用户名，session 结束时统一清理
CREATED_USERS = []


def pytest_configure(config):
    os.makedirs(settings.LOG_DIR, exist_ok=True)
    os.makedirs(settings.ALLURE_RESULTS_DIR, exist_ok=True)


@pytest.fixture(scope="session", autouse=True)
def service_available():
    """跑用例前先确认后端在线"""
    client = ApiClient(name="health-check")
    try:
        resp = client.get("/")
    except Exception as exc:
        pytest.exit(
            "连不上被测服务 {}：{}\n"
            "请先启动后端：uvicorn main:app --host 127.0.0.1 --port 8000".format(settings.BASE_URL, exc),
            returncode=2,
        )
    if resp.status_code != 200:
        pytest.exit("被测服务异常：GET / 返回 HTTP {}".format(resp.status_code), returncode=2)
    log.info("被测服务可用：%s", settings.BASE_URL)


@pytest.fixture(scope="session", autouse=True)
def allure_environment():
    """把环境信息写进 allure 报告首页的 Environment 区。"""
    os.makedirs(os.path.dirname(settings.ALLURE_ENV_FILE), exist_ok=True)
    with open(settings.ALLURE_ENV_FILE, "w", encoding="utf-8") as fp:
        fp.write("BASE_URL={}\n".format(settings.BASE_URL))
        fp.write("Python={}\n".format(sys.version.split()[0]))
        fp.write("Platform={}\n".format(sys.platform))
        fp.write("Cleanup={}\n".format(settings.CLEANUP))


@pytest.fixture(scope="session", autouse=True)
def cleanup_created_users(service_available):
    """整个 session 跑完后清理测试用户及其收藏/历史/token。"""
    yield
    if not settings.CLEANUP:
        log.info("CLEANUP=false，跳过数据清理")
        return
    if not CREATED_USERS:
        return
    db_cleaner.delete_users(CREATED_USERS)


# ---------------- 客户端 ----------------

@pytest.fixture()
def api():
    """未登录的 HTTP 客户端（不带 Authorization）。"""
    return ApiClient(name="anonymous")


@pytest.fixture(scope="session")
def session_client():
    """session 级只读客户端，用来查分类、新闻这类公共数据。"""
    return ApiClient(name="session")


@pytest.fixture()
def guest():
    """未登录场景下调用用户接口。"""
    return UserApi(ApiClient(name="guest"))


# ---------------- 测试账号 ----------------

@pytest.fixture()
def username():
    """每次都给一个没注册过的用户名。"""
    name = unique_username()
    CREATED_USERS.append(name)
    return name


@pytest.fixture()
def registered_user(username):
    """注册好一个用户，返回账号信息与 token。"""
    guest = UserApi(ApiClient(name="register"))
    with allure.step("前置：注册用户 " + username):
        resp = guest.register(username, settings.PASSWORD)
    body = resp.json()
    assert resp.status_code == 200 and body.get("code") == 200, "前置注册失败：" + resp.text
    data = body["data"]
    return {
        "username": username,
        "password": settings.PASSWORD,
        "token": data["token"],
        "user_id": data["userInfo"]["id"],
    }


@pytest.fixture()
def auth_api(registered_user):
    """带 token 的客户端。"""
    return ApiClient(token=registered_user["token"], name="authed")


@pytest.fixture()
def user(auth_api):
    """带 token 的用户接口调用对象。"""
    return UserApi(auth_api)


# ---------------- 公共业务数据 ----------------

@pytest.fixture(scope="session")
def category_id(session_client):
    """取一个可用的新闻分类 ID，库里没数据就跳过相关用例。"""
    resp = NewsApi(session_client).categories()
    items = resp.json().get("data") or []
    if not items:
        pytest.skip("数据库没有新闻分类数据，跳过新闻相关用例")
    return items[0]["id"]


@pytest.fixture(scope="session")
def news_id(session_client, category_id):
    """取该分类下的一条新闻 ID。"""
    resp = NewsApi(session_client).list(category_id=category_id, page=1, page_size=1)
    items = (resp.json().get("data") or {}).get("list") or []
    if not items:
        pytest.skip("分类 {} 下没有新闻数据，跳过相关用例".format(category_id))
    return items[0]["id"]


@pytest.fixture()
def clean_history(news_id):
    """历史表的前置数据。
    """
    removed = db_cleaner.delete_history_by_news(news_id)
    if removed is None:
        pytest.skip("未安装 pymysql，无法准备历史表前置数据")
    log.info("清理新闻 %s 的历史记录 %s 条", news_id, removed)
