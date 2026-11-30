# -*- coding: utf-8 -*-
"""统一断言封装。
后端有两种响应格式：
1. 业务响应：{"code": 200, "message": "...", "data": ...}
2. 框架参数校验失败（422）：{"detail": [...]}
"""
import json
import allure


def body_of(response):
    try:
        return response.json()
    except ValueError:
        return {"_raw": response.text[:1000]}


def _dump(response):
    return "HTTP {} {}".format(response.status_code,
                               json.dumps(body_of(response), ensure_ascii=False)[:1500])


def assert_status(response, expected=200):
    """断言 HTTP 状态码。"""
    with allure.step("断言 HTTP 状态码 == {}".format(expected)):
        assert response.status_code == expected, "期望 HTTP {}，实际 {}".format(expected, _dump(response))
    return response


def assert_unified(response):
    """断言响应是统一结构，返回完整 body。"""
    body = body_of(response)
    with allure.step("断言响应为统一结构 {code, message, data}"):
        assert isinstance(body, dict), "响应不是 JSON 对象：{}".format(_dump(response))
        missing = {"code", "message", "data"} - set(body)
        assert not missing, "响应缺少字段 {}：{}".format(missing, _dump(response))
    return body


def assert_code(response, expected=200):
    """断言业务码。"""
    body = assert_unified(response)
    with allure.step("断言业务码 code == {}".format(expected)):
        assert body["code"] == expected, "期望 code {}，实际 {}，message={}".format(
            expected, body["code"], body["message"])
    return body


def assert_message(response, expected_text=None, contains=None):
    """断言 message，支持全等或包含。"""
    body = assert_unified(response)
    message = str(body.get("message"))
    if expected_text is not None:
        with allure.step("断言 message == {}".format(expected_text)):
            assert message == expected_text, "期望 message={}，实际={}".format(expected_text, message)
    if contains is not None:
        with allure.step("断言 message 包含 {}".format(contains)):
            assert contains in message, "期望 message 包含 {}，实际={}".format(contains, message)
    return message


def assert_success(response):
    """成功响应：HTTP 200 + code 200，返回 data。"""
    assert_status(response, 200)
    body = assert_code(response, 200)
    return body["data"]


def assert_keys(data, keys):
    """断言字段齐全"""
    with allure.step("断言字段存在 {}".format(list(keys))):
        assert isinstance(data, dict), "期望 dict，实际 {}".format(type(data))
        missing = [key for key in keys if key not in data]
        assert not missing, "缺少字段 {}，实际字段 {}".format(missing, sorted(data))
    return data
