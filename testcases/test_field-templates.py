import datetime
import random

import jsonpath
import pytest

from common.requests_util import BaseRequest
from common.yaml_util import read_yaml


def get_today_date():
    """获取当前时间，格式：2024-01-15 """
    return datetime.datetime.now().strftime("%Y-%m-%d")

@pytest.fixture(scope="class")
def field_id(base_url, auth_headers):
    time = datetime.datetime.now().strftime("%Y-%m-%d")
    # 构建请求参数
    payload = {
        "name":f"模板名称{time}"
    }

    # 发送请求
    url = f"{base_url}/api/monitor/field-templates"
    res = BaseRequest().send_request(method="post", url=url, params=payload, headers=auth_headers)
    field_id = jsonpath.JSONPath("$.data.id").parse(res.json())[0]
    return field_id


class Test_field_templates:

    field_templates_id = None
    test_data = read_yaml("./yaml/test_field_templates.yaml")["add_field_templates_case"]

    @pytest.mark.parametrize("case", test_data[:3])
    def test_add_field_templates(self, base_url, auth_headers, case):
        """ 添加模板字段 """
        time = datetime.datetime.now().strftime("%Y-%m-%d")
        random_number = random.randint(1, 9)
        if case.get("title") == "模板添加成功":
            case["name"] = f"模板名称{random_number}/{time}"

        # 构建请求参数
        payload = {
            "name" : case["name"]
        }

        # 发送请求
        url = f"{base_url}/api/monitor/field-templates"
        res = BaseRequest().send_request(method="post", url=url, params=payload, headers=auth_headers)
        code = jsonpath.JSONPath("$.code").parse(res.json())[0]

        if code == 0:
            # 断言成功情况
            assert code == case["expected"]["code"]
            Test_field_templates.field_templates_id = jsonpath.JSONPath("$.data.id").parse(res.json())[0]
        else:
            # 账号或密码不能为空的情况处理
            assert code == case["expected"]["code"]
            assert case["expected"]["error_msg"] == res.json()["msg"]
            assert case["expected"]["code"] == res.json()["code"]

    @pytest.mark.parametrize("case", test_data[3:7])
    def test_edit_field_templates(self, base_url, auth_headers, field_id, case):
        """ 编辑模板 """
        keywords = ["模板编辑成功", "模板名称超过30个字符","模板名称为空"]
        if any(keyword in case.get("title", "") for keyword in keywords):
            case["id"] = field_id

        # 构建请求参数
        payload = {
            "id":case["id"],
            "name" : case["name"]
        }

        # 发送请求
        url = f"{base_url}/api/monitor/field-templates/{payload['id']}"
        res = BaseRequest().send_request(method="put", url=url, params=payload, headers=auth_headers)
        code = jsonpath.JSONPath("$.code").parse(res.json())[0]

        if code == 0:
            # 断言成功情况
            assert code == case["expected"]["code"]
        else:
            # 账号或密码不能为空的情况处理
            assert code == case["expected"]["code"]
            assert case["expected"]["error_msg"] == res.json()["msg"]
            assert case["expected"]["code"] == res.json()["code"]

    @pytest.mark.parametrize("case", test_data[7:])
    def test_add_field_names(self, base_url, auth_headers, field_id, case):

        fields_string = ["可达鸭", "急冻鸟", "皮卡丘", "妙蛙种子", "杰尼龟", "飞天螳螂 ", "拉达"]
        fields = random.choice(fields_string)

        keywords= ["字段名称添加"]
        if any(keyword in case.get("title", "") for keyword in keywords):
            case["fields"] = fields

        # 构建请求参数
        payload = {
            "id": field_id,
            "fields": case["fields"]
        }

        # 发送请求
        url = f"{base_url}/api/monitor/field-templates/{payload['id']}/fields"
        res = BaseRequest().send_request(method="post", url=url, params=payload, headers=auth_headers)
        code = jsonpath.JSONPath("$.code").parse(res.json())[0]
        if code == 0:
            # 断言成功情况
            assert code == case["expected"]["code"]
        else:
            # 账号或密码不能为空的情况处理
            assert code == case["expected"]["code"]
            assert case["expected"]["error_msg"] == res.json()["msg"]
            assert case["expected"]["code"] == res.json()["code"]

    def test_del_field_templates(self, base_url, auth_headers, field_id):
        """ 删除模板 """
        # 构建请求参数
        for field_ids in field_id,Test_field_templates.field_templates_id:
            payload = {
                "id": field_ids
            }

            # 发送请求
            url = f"{base_url}/api/monitor/field-templates/{field_ids}"
            res = BaseRequest().send_request(method="delete", url=url, params=payload, headers=auth_headers)
            code = jsonpath.JSONPath("$.code").parse(res.json())[0]
            assert code == 0






























