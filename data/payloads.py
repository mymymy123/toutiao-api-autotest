# -*- coding: utf-8 -*-
"""测试数据生成。

用户名随机化是必须的：user 表 username 有唯一索引，写死用户名第二次跑就会撞 400。
"""
import uuid

from config.settings import settings


def unique_username(prefix="auto_"):
    """随机用户名，避开 user 表的 username_UNIQUE 约束。"""
    return prefix + uuid.uuid4().hex[:10]


def register_payload(username=None, password=None):
    return {
        "username": username or unique_username(),
        "password": password or settings.PASSWORD,
    }


def change_password_payload(old_password, new_password):
    return {"oldPassword": old_password, "newPassword": new_password}


def news_ref_payload(news_id):
    """收藏和历史都只需要 newsId。"""
    return {"newsId": news_id}
