# -*- coding: utf-8 -*-
"""历史模块用例：/api/history/*，全部需要登录。
"""
import allure
import pytest
from api.history_api import HistoryApi
from common.assertor import (assert_keys, assert_message, assert_status,
                             assert_success)


@allure.epic("历史模块")
@allure.feature("浏览历史")
class TestHistory:
    @pytest.mark.smoke
    @pytest.mark.p0
    @allure.story("新增历史")
    @allure.title("新增历史：返回记录，news_id 正确")
    def test_add(self, auth_api, news_id, clean_history):
        data = assert_success(HistoryApi(auth_api).add(news_id))
        assert_keys(data, ["id", "user_id", "news_id", "view_time"])
        assert data["news_id"] == news_id

    @pytest.mark.p0
    @allure.story("历史列表")
    @allure.title("列表结构正确，能查到刚浏览的新闻")
    def test_list(self, auth_api, news_id, clean_history):
        api = HistoryApi(auth_api)
        assert_success(api.add(news_id))

        data = assert_success(api.list(page=1, page_size=100))
        assert_keys(data, ["list", "total", "hasMore"])
        assert data["total"] >= 1

        item = data["list"][0]
        assert_keys(item, ["id", "title", "categoryId", "historyId", "viewTime"])
        assert item["id"] == news_id

    @pytest.mark.p0
    @allure.story("删除历史")
    @allure.title("删除单条历史：成功后重复删除 404")
    def test_delete(self, auth_api, news_id, clean_history):
        api = HistoryApi(auth_api)
        assert_success(api.add(news_id))

        assert_success(api.delete(news_id))

        resp = api.delete(news_id)
        assert_status(resp, 404)
        assert_message(resp, expected_text="该记录不存在")

    @allure.story("清空历史")
    @allure.title("清空历史：列表归零，message 带清除条数")
    def test_clear(self, auth_api, news_id, clean_history):
        api = HistoryApi(auth_api)
        assert_success(api.add(news_id))

        resp = api.clear()
        assert_success(resp)
        assert "浏览历史清空成功" in resp.json()["message"]

        assert assert_success(api.list())["total"] == 0

    @pytest.mark.negative
    @allure.story("新增历史")
    @allure.title("未登录新增历史：422")
    def test_add_without_token(self, api, news_id):
        resp = api.post("/api/history/add", json_body={"newsId": news_id})
        assert_status(resp, 422)

    @pytest.mark.negative
    @allure.story("新增历史")
    @allure.title("给不存在的新闻加历史：400 关联数据不存在")
    def test_add_news_not_exist(self, auth_api):
        resp = HistoryApi(auth_api).add(999999999)
        assert_status(resp, 400)
        assert_message(resp, expected_text="关联数据不存在")

    @pytest.mark.negative
    @allure.story("历史列表")
    @allure.title("news_id 传非数字：422")
    def test_delete_invalid_news_id(self, auth_api):
        resp = auth_api.delete("/api/history/delete/abc")
        assert_status(resp, 422)
