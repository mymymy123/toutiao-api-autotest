# -*- coding: utf-8 -*-
"""收藏模块接口：/api/favorite/*，全部需要登录"""
from api.base_api import BaseApi


class FavoriteApi(BaseApi):
    PREFIX = "/api/favorite"

    def check(self, news_id):
        """GET /api/favorite/check?newsId= -> {isFavorite}"""
        return self.client.get(self.url("/check"), params={"newsId": news_id})

    def add(self, news_id):
        """POST /api/favorite/add {newsId}"""
        return self.client.post(self.url("/add"), json_body={"newsId": news_id})

    def remove(self, news_id):
        """DELETE /api/favorite/remove?newsId="""
        return self.client.delete(self.url("/remove"), params={"newsId": news_id})

    def list(self, page=1, page_size=10):
        """GET /api/favorite/list?page=&pageSize="""
        return self.client.get(self.url("/list"), params={"page": page, "pageSize": page_size})

    def clear(self):
        """DELETE /api/favorite/clear"""
        return self.client.delete(self.url("/clear"))
