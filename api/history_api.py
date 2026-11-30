# -*- coding: utf-8 -*-
"""历史模块接口：/api/history/*，全部需要登录"""
from api.base_api import BaseApi


class HistoryApi(BaseApi):
    PREFIX = "/api/history"

    def add(self, news_id):
        """POST /api/history/add {newsId}"""
        return self.client.post(self.url("/add"), json_body={"newsId": news_id})

    def list(self, page=1, page_size=100):
        """GET /api/history/list?page=&pageSize="""
        return self.client.get(self.url("/list"), params={"page": page, "pageSize": page_size})

    def delete(self, news_id):
        """DELETE /api/history/delete/{news_id}"""
        return self.client.delete(self.url("/delete/" + str(news_id)))

    def clear(self):
        """DELETE /api/history/clear"""
        return self.client.delete(self.url("/clear"))
