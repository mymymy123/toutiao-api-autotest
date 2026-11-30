# -*- coding: utf-8 -*-
"""数据库清理工具,测试结束后删除测试数据"""
from common.logger import get_logger
from config.settings import settings

log = get_logger("db_cleaner")

try:
    import pymysql
except ImportError:  # 可选依赖
    pymysql = None


def _connect():
    if pymysql is None:
        log.warning("未安装 pymysql，跳过数据库操作（pip install PyMySQL）")
        return None
    try:
        return pymysql.connect(
            host=settings.DB_HOST,
            port=settings.DB_PORT,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD,
            database=settings.DB_NAME,
            charset="utf8mb4",
            autocommit=False,
        )
    except Exception as exc:
        log.warning("连接数据库失败，跳过数据清理：%s", exc)
        return None


def delete_users(usernames):
    """删除测试用户及其收藏、历史、token，返回删除的用户数。"""
    if not usernames:
        return 0
    conn = _connect()
    if conn is None:
        return 0
    try:
        with conn.cursor() as cur:
            placeholders = ",".join(["%s"] * len(usernames))
            cur.execute("SELECT id FROM user WHERE username IN (" + placeholders + ")", list(usernames))
            ids = [row[0] for row in cur.fetchall()]
            if not ids:
                return 0
            id_placeholders = ",".join(["%s"] * len(ids))
            for table in ("favorite", "history", "user_token"):
                cur.execute("DELETE FROM " + table + " WHERE user_id IN (" + id_placeholders + ")", ids)
            cur.execute("DELETE FROM user WHERE id IN (" + id_placeholders + ")", ids)
        conn.commit()
        log.info("已删除测试用户 %s 个", len(ids))
        return len(ids)
    except Exception as exc:
        conn.rollback()
        log.warning("清理测试用户失败：%s", exc)
        return 0
    finally:
        conn.close()


def delete_history_by_news(news_id):
    """删除某条新闻的全部浏览历史，返回删除行数；数据库不可用时返回 None。"""
    conn = _connect()
    if conn is None:
        return None
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM history WHERE news_id = %s", (news_id,))
            count = cur.rowcount
        conn.commit()
        return count
    except Exception as exc:
        conn.rollback()
        log.warning("清理历史记录失败：%s", exc)
        return None
    finally:
        conn.close()
