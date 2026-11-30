# -*- coding: utf-8 -*-
"""HTTP 客户端封装。
"""
import json
import time

import allure
import requests

from common.logger import get_logger
from config.settings import settings

log = get_logger("api.http")

_ATTACH_MAX = 4000  # 附件里最多保留多少字符


def _is_json(resp):
    return "json" in (resp.headers.get("Content-Type") or "").lower()


class ApiClient:
    """一个 ApiClient 对应一个身份（未登录 / 某个用户）。"""

    def __init__(self, base_url=None, token=None, name="client"):
        self.base_url = (base_url or settings.BASE_URL).rstrip("/")
        self.name = name
        self.token = token
        self.session = requests.Session()
        self.session.headers.update(settings.DEFAULT_HEADERS)

    # ---------------- token ----------------

    def set_token(self, token):
        self.token = token
        return self

    def clear_token(self):
        self.token = None
        return self

    def _headers(self, extra=None):
        headers = {}
        if self.token:
        
            headers["Authorization"] = self.token
        if extra:
            headers.update(extra)
        return headers

    # ---------------- 请求 ----------------

    def request(self, method, path, params=None, json_body=None, headers=None, **kwargs):
        url = self.base_url + "/" + str(path).lstrip("/")
        started = time.time()
        try:
            resp = self.session.request(
                method=method.upper(),
                url=url,
                params=params,
                json=json_body,
                headers=self._headers(headers),
                timeout=settings.TIMEOUT,
                **kwargs,
            )
        except requests.RequestException as exc:
            log.error("%s %s 请求异常：%s", method.upper(), url, exc)
            raise
        cost = round((time.time() - started) * 1000, 1)
        self._record(method.upper(), url, params, json_body, resp, cost)
        return resp

    def get(self, path, params=None, **kwargs):
        return self.request("GET", path, params=params, **kwargs)

    def post(self, path, json_body=None, **kwargs):
        return self.request("POST", path, json_body=json_body, **kwargs)

    def put(self, path, json_body=None, **kwargs):
        return self.request("PUT", path, json_body=json_body, **kwargs)

    def delete(self, path, params=None, **kwargs):
        return self.request("DELETE", path, params=params, **kwargs)

    # ---------------- 记录 ----------------

    def _record(self, method, url, params, body, resp, cost):
        log.info("%s %s params=%s body=%s -> HTTP %s %sms",
                 method, url, params, body, resp.status_code, cost)
        text = resp.text if len(resp.text) <= _ATTACH_MAX else resp.text[:_ATTACH_MAX] + "...(已截断)"
        log.debug("响应体：%s", text)

        request_text = "{} {}\nparams={}\nbody={}\nAuthorization={}".format(
            method, url, params,
            json.dumps(body, ensure_ascii=False) if body is not None else None,
            self.token,
        )
        try:
            allure.attach(request_text, name="请求 " + method, attachment_type=allure.attachment_type.TEXT)
            allure.attach(
                text,
                name="响应 HTTP {}".format(resp.status_code),
                attachment_type=allure.attachment_type.JSON if _is_json(resp) else allure.attachment_type.TEXT,
            )
        except Exception:  # 不在 allure 上下文里运行时忽略
            pass
