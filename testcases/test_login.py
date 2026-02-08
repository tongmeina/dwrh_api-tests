import jsonpath
import pytest
from common.requests_util import BaseRequest
from common.yaml_util import write_yaml,read_yaml

class Test_loginAPI:

    # 登录接口（类的实例方法）
    test_data = read_yaml("./yaml/test_login.yaml")["login_cases"]
    @pytest.mark.parametrize("case",test_data)
    def test_login(self, base_url,case):
        url = f"{base_url}/api/monitor/web-user/login"
        payload = {
            "account": case["account"],
            "password": case["password"]
        }
        res = BaseRequest().send_request(method="post", url=url, params=payload)
        code = jsonpath.JSONPath("$.code").parse(res.json())[0]

        if code == 0:
            # 成功情况处理
            token = jsonpath.JSONPath("$.data.token").parse(res.json())[0]
            print(f"获取到的Token: {token}")
            # 断言成功情况
            assert code == case["expected"]["code"]
        else:
            # 账号或密码不能为空的情况处理
            assert code == case["expected"]["code"]
            assert case["expected"]["error_msg"] == res.json()["msg"]
            assert case["expected"]["code"] == res.json()["code"]

