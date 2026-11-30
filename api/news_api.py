"""新闻模块接口：/api/news/*"""
from api.base_api import BaseApi


class NewsApi(BaseApi):
    PREFIX = "/api/news"

    def categories(self, skip=0, limit=100):
        """GET /api/news/categories"""
        return self.client.get(self.url("/categories"), params={"skip": skip, "limit": limit})

    def list(self, category_id, page=1, page_size=10):
        """GET /api/news/list?categoryId=&page=&pageSize=，pageSize 上限 100"""
        return self.client.get(self.url("/list"), params={
            "categoryId": category_id,
            "page": page,
            "pageSize": page_size,
        })

    def detail(self, news_id):
        """GET /api/news/detail?id="""
        return self.client.get(self.url("/detail"), params={"id": news_id})
