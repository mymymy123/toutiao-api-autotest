# -*- coding: utf-8 -*-
"""基础可用性：服务活着、文档能开、四组路由都在。"""
import allure
import pytest

from common.assertor import assert_status


@allure.epic("基础可用性")
@allure.feature("服务连通性")
class TestSmoke:
    @pytest.mark.smoke
    @pytest.mark.p0
    @allure.story("健康检查")
    @allure.title("GET / 返回 hello")
    def test_root(self, api):
        resp = api.get("/")
        assert_status(resp, 200)
        assert resp.json() == {"msg": "hello"}

    @pytest.mark.smoke
    @allure.story("接口文档")
    @allure.title("openapi.json 已挂载用户/新闻/收藏/历史四组路由")
    def test_openapi_paths(self, api):
        resp = api.get("/openapi.json")
        assert_status(resp, 200)
        paths = resp.json().get("paths", {})
        expected = [
            "/api/user/register",
            "/api/user/login",
            "/api/user/info",
            "/api/user/update",
            "/api/user/password",
            "/api/news/categories",
            "/api/news/list",
            "/api/news/detail",
            "/api/favorite/add",
            "/api/favorite/remove",
            "/api/favorite/list",
            "/api/history/add",
            "/api/history/list",
            "/api/history/clear",
        ]
        missing = [path for path in expected if path not in paths]
        assert not missing, "接口文档里缺少接口：{}".format(missing)

    @allure.story("接口文档")
    @allure.title("/docs 可访问")
    def test_swagger_ui(self, api):
        resp = api.get("/docs")
        assert_status(resp, 200)
        assert "swagger" in resp.text.lower()
