# -*- coding: utf-8 -*-
"""用户模块用例：/api/user/*"""
import allure
import pytest

from common.assertor import (assert_code, assert_keys, assert_message,
                             assert_status, assert_success)
from config.settings import settings
from data.payloads import unique_username


@allure.epic("用户模块")
@allure.feature("注册")
class TestRegister:
    @pytest.mark.smoke
    @pytest.mark.p0
    @allure.story("注册")
    @allure.title("注册成功：返回 token 与 userInfo，带默认头像和 unknown 性别")
    def test_register_success(self, guest, username):
        resp = guest.register(username, settings.PASSWORD)
        data = assert_success(resp)
        assert_keys(data, ["token", "userInfo"])
        assert data["token"], "token 不能为空"

        user_info = data["userInfo"]
        assert_keys(user_info, ["id", "username", "nickname", "avatar", "gender", "bio"])
        assert user_info["username"] == username
        assert isinstance(user_info["id"], int) and user_info["id"] > 0
        assert user_info["avatar"], "默认头像不能为空"
        assert user_info["gender"] == "unknown"

    @pytest.mark.negative
    @allure.story("注册")
    @allure.title("用户名重复：400 用户已存在")
    def test_register_duplicate_username(self, guest, registered_user):
        resp = guest.register(registered_user["username"], settings.PASSWORD)
        assert_status(resp, 400)
        assert_code(resp, 400)
        assert_message(resp, expected_text="用户已存在")

    @pytest.mark.negative
    @allure.story("注册")
    @allure.title("缺少 password 字段：422")
    def test_register_without_password(self, guest, username):
        resp = guest.client.post("/api/user/register", json_body={"username": username})
        assert_status(resp, 422)
        assert "detail" in resp.json()

    @pytest.mark.negative
    @allure.story("注册")
    @allure.title("空请求体：422")
    def test_register_empty_body(self, guest):
        resp = guest.client.post("/api/user/register", json_body={})
        assert_status(resp, 422)

    @pytest.mark.negative
    @allure.story("注册")
    @allure.title("password 传数字：422")
    def test_register_password_wrong_type(self, guest, username):
        resp = guest.client.post("/api/user/register",
                                 json_body={"username": username, "password": 123456})
        assert_status(resp, 422)


@allure.epic("用户模块")
@allure.feature("登录")
class TestLogin:
    @pytest.mark.smoke
    @pytest.mark.p0
    @allure.story("登录")
    @allure.title("登录成功：返回 token 与 userInfo")
    def test_login_success(self, guest, registered_user):
        resp = guest.login(registered_user["username"], registered_user["password"])
        data = assert_success(resp)
        assert data["token"]
        assert data["userInfo"]["username"] == registered_user["username"]
        assert data["userInfo"]["id"] == registered_user["user_id"]

    @pytest.mark.negative
    @allure.story("登录")
    @allure.title("密码错误：401 用户名或密码错误")
    def test_login_wrong_password(self, guest, registered_user):
        resp = guest.login(registered_user["username"], "definitely_wrong_pwd")
        assert_status(resp, 401)
        assert_code(resp, 401)
        assert_message(resp, expected_text="用户名或密码错误")

    @pytest.mark.negative
    @allure.story("登录")
    @allure.title("用户不存在：401，与密码错误返回一致")
    def test_login_user_not_exist(self, guest):
        resp = guest.login(unique_username("nobody_"), settings.PASSWORD)
        assert_status(resp, 401)
        assert_message(resp, expected_text="用户名或密码错误")


@allure.epic("用户模块")
@allure.feature("用户信息")
class TestUserInfo:
    @pytest.mark.smoke
    @pytest.mark.p0
    @allure.story("查询信息")
    @allure.title("带 token 查询用户信息")
    def test_get_info(self, user, registered_user):
        data = assert_success(user.info())
        assert_keys(data, ["id", "username", "nickname", "avatar", "gender", "bio"])
        assert data["username"] == registered_user["username"]
        assert data["id"] == registered_user["user_id"]

    @pytest.mark.negative
    @allure.story("查询信息")
    @allure.title("不带 Authorization 头：422")
    def test_get_info_without_token(self, api):
        resp = api.get("/api/user/info")
        assert_status(resp, 422)

    @pytest.mark.negative
    @allure.story("查询信息")
    @allure.title("无效 token：401")
    def test_get_info_with_invalid_token(self, api):
        api.set_token("invalid-token-for-autotest")
        resp = api.get("/api/user/info")
        assert_status(resp, 401)
        assert_code(resp, 401)


@allure.epic("用户模块")
@allure.feature("更新资料")
class TestUpdateProfile:
    @pytest.mark.p0
    @allure.story("更新资料")
    @allure.title("更新昵称与简介：返回新值，再次查询一致")
    def test_update_nickname_and_bio(self, user):
        resp = user.update(nickname="自动化昵称", bio="pytest 写入的简介")
        data = assert_success(resp)
        assert data["nickname"] == "自动化昵称"
        assert data["bio"] == "pytest 写入的简介"

        latest = assert_success(user.info())
        assert latest["nickname"] == "自动化昵称"
        assert latest["bio"] == "pytest 写入的简介"

    @allure.story("更新资料")
    @allure.title("只传一个字段：另一个字段保持原值")
    def test_update_partial_fields(self, user):
        assert_success(user.update(nickname="第一版昵称"))
        data = assert_success(user.update(bio="只改简介"))
        assert data["nickname"] == "第一版昵称"
        assert data["bio"] == "只改简介"

    @allure.story("更新资料")
    @allure.title("空 body 更新：200，资料字段保持不变")
    def test_update_empty_body_keeps_data(self, user):
        assert_success(user.update(nickname="空body前的昵称"))
        data = assert_success(user.update())
        assert data["nickname"] == "空body前的昵称"
        latest = assert_success(user.info())
        assert latest["nickname"] == "空body前的昵称"


@allure.epic("用户模块")
@allure.feature("修改密码")
class TestChangePassword:
    @pytest.mark.p0
    @allure.story("修改密码")
    @allure.title("改密成功：新密码能登录，旧密码 401")
    def test_change_password(self, user, guest, registered_user):
        assert_success(user.change_password(registered_user["password"], settings.NEW_PASSWORD))

        new_login = guest.login(registered_user["username"], settings.NEW_PASSWORD)
        assert assert_success(new_login)["token"]

        old_login = guest.login(registered_user["username"], registered_user["password"])
        assert_status(old_login, 401)

    @allure.story("修改密码")
    @allure.title("改密后旧 token 仍可用")
    def test_old_token_still_valid_after_change(self, user, registered_user):
        assert_success(user.change_password(registered_user["password"], settings.NEW_PASSWORD))
        assert_success(user.info())

    @pytest.mark.negative
    @allure.story("修改密码")
    @allure.title("旧密码错误：500 修改密码失败")
    def test_change_password_wrong_old(self, user):
        resp = user.change_password("wrong_old_password", settings.NEW_PASSWORD)
        assert_status(resp, 500)
        assert_message(resp, expected_text="修改密码失败")

    @pytest.mark.negative
    @allure.story("修改密码")
    @allure.title("新密码少于 6 位：422")
    def test_change_password_too_short(self, user, registered_user):
        resp = user.change_password(registered_user["password"], "12345")
        assert_status(resp, 422)

    @pytest.mark.negative
    @allure.story("修改密码")
    @allure.title("用错误字段 old_password 传参：422")
    def test_change_password_snake_case_rejected(self, auth_api):
        resp = auth_api.put("/api/user/password",
                            json_body={"old_password": "x", "new_password": "123456"})
        assert_status(resp, 422)
