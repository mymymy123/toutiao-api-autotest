# -*- coding: utf-8 -*-
"""全局配置。
"""
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Settings:
    """被测服务与运行期配置。"""

    # ---------- 被测服务 ----------
    BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000").rstrip("/")
    TIMEOUT = float(os.getenv("API_TIMEOUT", "15"))

    # ---------- 日志与 allure ----------
    LOG_DIR = os.getenv("LOG_DIR", os.path.join(BASE_DIR, "log"))
    ALLURE_RESULTS_DIR = os.getenv("ALLURE_RESULTS_DIR", os.path.join(BASE_DIR, "report"))
    ALLURE_ENV_FILE = os.path.join(ALLURE_RESULTS_DIR, "environment.properties")

    # ---------- 测试数据清理（可选，依赖 pymysql） ----------
    CLEANUP = os.getenv("CLEANUP", "true").lower() in ("1", "true", "yes")
    DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT = int(os.getenv("DB_PORT", "3306"))
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "root123")
    DB_NAME = os.getenv("DB_NAME", "news_app")

    # ---------- 公共测试数据 ----------
    PASSWORD = os.getenv("TEST_PASSWORD", "test123456")
    NEW_PASSWORD = os.getenv("TEST_NEW_PASSWORD", "newpass123")

    DEFAULT_HEADERS = {"Content-Type": "application/json"}


settings = Settings()
