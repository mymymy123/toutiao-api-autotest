# -*- coding: utf-8 -*-
"""接口层基类：只持有 client，不做业务判断。"""
from common.client import ApiClient


class BaseApi:
    PREFIX = ""

    def __init__(self, client=None):
        self.client = client or ApiClient()

    def url(self, path):
        return self.PREFIX + path
