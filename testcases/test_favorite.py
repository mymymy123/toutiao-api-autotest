# -*- coding: utf-8 -*-
"""收藏模块用例：/api/favorite/*
"""
import allure
import pytest

from api.favorite_api import FavoriteApi
from common.assertor import (assert_code, assert_keys, assert_message,
                             assert_status, assert_success)


@allure.epic("收藏模块")
@allure.feature("收藏状态")
class TestFavoriteStatus:
    @pytest.mark.smoke
    @pytest.mark.p0
    @allure.story("收藏/取消收藏")
    @allure.title("新用户未收藏 -> 添加收藏 -> 已收藏")
    def test_add_then_check(self, auth_api, news_id):
        api = FavoriteApi(auth_api)
        assert assert_success(api.check(news_id))["isFavorite"] is False

        data = assert_success(api.add(news_id))
        assert_keys(data, ["id", "user_id", "news_id"])
        assert data["news_id"] == news_id

        assert assert_success(api.check(news_id))["isFavorite"] is True

    @pytest.mark.negative
    @allure.story("收藏/取消收藏")
    @allure.title("重复收藏：400")
    def test_add_duplicate(self, auth_api, news_id):
        api = FavoriteApi(auth_api)
        assert_success(api.add(news_id))
        resp = api.add(news_id)
        assert_status(resp, 400)
        assert_code(resp, 400)

    @pytest.mark.negative
    @allure.story("收藏/取消收藏")
    @allure.title("收藏不存在的新闻：400 关联数据不存在")
    def test_add_news_not_exist(self, auth_api):
        resp = FavoriteApi(auth_api).add(999999999)
        assert_status(resp, 400)
        assert_message(resp, expected_text="关联数据不存在")

    @pytest.mark.negative
    @allure.story("收藏/取消收藏")
    @allure.title("未登录收藏：422（缺 Authorization 头）")
    def test_add_without_token(self, api, news_id):
        resp = api.post("/api/favorite/add", json_body={"newsId": news_id})
        assert_status(resp, 422)

    @pytest.mark.negative
    @allure.story("收藏/取消收藏")
    @allure.title("newsId 传非数字：422")
    def test_add_invalid_payload(self, auth_api):
        resp = auth_api.post("/api/favorite/add", json_body={"newsId": "abc"})
        assert_status(resp, 422)


@allure.epic("收藏模块")
@allure.feature("收藏列表")
class TestFavoriteList:
    @pytest.mark.p0
    @allure.story("列表")
    @allure.title("列表包含刚收藏的新闻")
    def test_list_contains_favorite(self, auth_api, news_id):
        api = FavoriteApi(auth_api)
        assert_success(api.add(news_id))

        data = assert_success(api.list(page=1, page_size=10))
        assert_keys(data, ["list", "total", "hasMore"])
        assert data["total"] == 1

        item = data["list"][0]
        assert_keys(item, ["id", "title", "categoryId", "views", "favoriteId", "favoriteTime"])
        assert item["id"] == news_id

    @allure.story("列表")
    @allure.title("分页参数校验：page=0 返回 422")
    def test_list_page_invalid(self, auth_api):
        resp = auth_api.get("/api/favorite/list", params={"page": 0})
        assert_status(resp, 422)

    @pytest.mark.p0
    @allure.story("列表")
    @allure.title("取消收藏：状态回到未收藏，重复取消 404")
    def test_remove(self, auth_api, news_id):
        api = FavoriteApi(auth_api)
        assert_success(api.add(news_id))

        assert_success(api.remove(news_id))
        assert assert_success(api.check(news_id))["isFavorite"] is False

        resp = api.remove(news_id)
        assert_status(resp, 404)
        assert_message(resp, expected_text="收藏记录不存在")

    @allure.story("列表")
    @allure.title("清空收藏：列表归零，message 带删除条数")
    def test_clear(self, auth_api, news_id):
        api = FavoriteApi(auth_api)
        assert_success(api.add(news_id))

        resp = api.clear()
        assert_success(resp)
        assert "条收藏记录" in resp.json()["message"]

        assert assert_success(api.list())["total"] == 0
        assert assert_success(api.check(news_id))["isFavorite"] is False
