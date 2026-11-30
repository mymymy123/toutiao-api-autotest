"""用户模块接口：/api/user/*"""
from api.base_api import BaseApi


class UserApi(BaseApi):
    PREFIX = "/api/user"

    def register(self, username, password):
        """POST /api/user/register -> {token, userInfo}"""
        return self.client.post(self.url("/register"),
                                json_body={"username": username, "password": password})

    def login(self, username, password):
        """POST /api/user/login -> {token, userInfo}"""
        return self.client.post(self.url("/login"),
                                json_body={"username": username, "password": password})

    def info(self):
        """GET /api/user/info，需要 Authorization 头"""
        return self.client.get(self.url("/info"))

    def update(self, **fields):
        """PUT /api/user/update"""
        return self.client.put(self.url("/update"), json_body=fields)

    def change_password(self, old_password, new_password):
        """PUT /api/user/password，newPassword 最少 6 位"""
        return self.client.put(self.url("/password"),
                               json_body={"oldPassword": old_password,
                                          "newPassword": new_password})
