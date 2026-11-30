# -*- coding: utf-8 -*-
"""新闻模块用例：/api/news/*"""
import allure
import pytest

from api.news_api import NewsApi
from common.assertor import (assert_code, assert_keys, assert_message,
                             assert_status, assert_success)


@allure.epic("新闻模块")
@allure.feature("分类列表")
class TestCategories:
    @pytest.mark.smoke
    @pytest.mark.p0
    @allure.story("分类")
    @allure.title("分类列表返回 id/name/sort_order")
    def test_categories(self, session_client):
        data = assert_success(NewsApi(session_client).categories())
        assert isinstance(data, list) and data, "分类列表为空，检查 news_category 表初始化数据"
        assert_keys(data[0], ["id", "name", "sort_order"])

    @allure.story("分类")
    @allure.title("连续两次请求结果一致（第二次命中 Redis 缓存）")
    def test_categories_cache_consistent(self, session_client):
        api = NewsApi(session_client)
        first = assert_success(api.categories())
        second = assert_success(api.categories())
        assert first == second


@allure.epic("新闻模块")
@allure.feature("新闻列表")
class TestNewsList:
    @pytest.mark.smoke
    @pytest.mark.p0
    @allure.story("列表")
    @allure.title("按分类分页查询：list/total/hasMore 结构正确")
    def test_list_success(self, session_client, category_id):
        data = assert_success(NewsApi(session_client).list(category_id=category_id, page=1, page_size=10))
        assert_keys(data, ["list", "total", "hasMore"])
        assert isinstance(data["list"], list)
        assert isinstance(data["total"], int)
        assert data["hasMore"] == (len(data["list"]) < data["total"])

    @allure.story("列表")
    @allure.title("pageSize=1 时最多返回一条")
    def test_list_page_size_min(self, session_client, category_id):
        data = assert_success(NewsApi(session_client).list(category_id=category_id, page=1, page_size=1))
        assert len(data["list"]) <= 1

    @allure.story("列表")
    @allure.title("pageSize=100 时最多返回100条")
    def test_list_page_size_max(self, session_client, category_id):
        data = assert_success(NewsApi(session_client).list(category_id=category_id, page=1, page_size=100))
        assert len(data["list"]) <= 100
    

    @allure.story("列表")
    @allure.title("第二页可正常查询")
    def test_list_page_two(self, session_client, category_id):
        data = assert_success(NewsApi(session_client).list(category_id=category_id, page=2, page_size=10))
        assert isinstance(data["list"], list)

    @allure.story("列表")
    @allure.title("不存在的分类：空列表")
    def test_list_unknown_category(self, session_client):
        data = assert_success(NewsApi(session_client).list(category_id=999999999))
        assert data["list"] == []
        assert data["total"] == 0
        assert data["hasMore"] is False

    @pytest.mark.negative
    @allure.story("列表")
    @allure.title("缺少必填 categoryId：422")
    def test_list_missing_category_id(self, session_client):
        resp = session_client.get("/api/news/list", params={"page": 1, "pageSize": 10})
        assert_status(resp, 422)

    @pytest.mark.negative
    @allure.story("列表")
    @allure.title("pageSize 超过 100：422")
    def test_list_page_size_over_limit(self, session_client, category_id):
        resp = session_client.get("/api/news/list",
                                  params={"categoryId": category_id, "pageSize": 101})
        assert_status(resp, 422)

    @pytest.mark.negative
    @allure.story("列表")
    @allure.title("categoryId 传非数字：422")
    def test_list_category_id_invalid(self, session_client):
        resp = session_client.get("/api/news/list", params={"categoryId": "abc"})
        assert_status(resp, 422)


@allure.epic("新闻模块")
@allure.feature("新闻详情")
class TestNewsDetail:
    @pytest.mark.smoke
    @pytest.mark.p0
    @allure.story("详情")
    @allure.title("详情返回正文、分类、相关新闻，相关新闻不含自己")
    def test_detail_success(self, session_client, news_id):
        data = assert_success(NewsApi(session_client).detail(news_id))
        assert_keys(data, ["id", "title", "content", "image", "author",
                           "publishTime", "categoryId", "views", "relatedNews"])
        assert data["id"] == news_id
        assert isinstance(data["relatedNews"], list)
        assert all(item["id"] != news_id for item in data["relatedNews"]), "相关新闻不应包含自己"
        assert len(data["relatedNews"]) <= 5

    @allure.story("详情")
    @allure.title("每次请求浏览量 +1")
    def test_detail_views_increase(self, session_client, news_id):
        api = NewsApi(session_client)
        first = assert_success(api.detail(news_id))["views"]
        second = assert_success(api.detail(news_id))["views"]
        assert second == first + 1

    @pytest.mark.negative
    @allure.story("详情")
    @allure.title("新闻不存在：404 news not found")
    def test_detail_not_found(self, session_client):
        resp = NewsApi(session_client).detail(999999999)
        assert_status(resp, 404)
        assert_code(resp, 404)
        assert_message(resp, expected_text="news not found")

    @pytest.mark.negative
    @allure.story("详情")
    @allure.title("缺少 id 参数：422")
    def test_detail_missing_id(self, session_client):
        resp = session_client.get("/api/news/detail")
        assert_status(resp, 422)

    @pytest.mark.negative
    @allure.story("详情")
    @allure.title("id 传非数字：422")
    def test_detail_invalid_id(self, session_client):
        resp = session_client.get("/api/news/detail", params={"id": "abc"})
        assert_status(resp, 422)
