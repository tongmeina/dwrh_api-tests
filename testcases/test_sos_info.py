import time

import jsonpath
import pytest

from common.requests_util import BaseRequest
from common.yaml_util import read_yaml


@pytest.fixture(scope="class")
def alarm_ids(base_url, auth_headers, addr_ids):
    """ 1002历史报警信息查询 """
    url = f"{base_url}/api/monitor/alarms/{addr_ids[1]}"
    payload = {
        "addr": addr_ids[1],
        "page": "",
        "pageSize": ""
    }
    res = BaseRequest().send_request(method="get", url=url, params=payload, headers=auth_headers)
    alarm_ids = jsonpath.JSONPath("$.data.items[*].id").parse(res.json())
    print(alarm_ids)
    print(type(alarm_ids))
    return alarm_ids

@pytest.fixture(scope="class")
def handle_id(base_url, auth_headers, addr_ids):
    """ 1002历史报警信息查询 """
    url = f"{base_url}/api/monitor/alarms/{addr_ids[1]}"
    payload = {
        "addr": addr_ids[1],
        "page": "",
        "pageSize": ""
    }
    res = BaseRequest().send_request(method="get", url=url, params=payload, headers=auth_headers)
    #提取最新报警信息ID进行消息手动处理
    handle_id = jsonpath.JSONPath("$.data.items[*].id").parse(res.json())[0]

    return handle_id

class Test_sos_info:

    """ SOS信息增删改查  """
    test_data= read_yaml("./yaml/test_sos_info.yaml")["sos_info_manager_case"]
    @pytest.mark.parametrize("case1", test_data[:2])
    def test_get_sos_info(self, base_url, auth_headers, addr_ids, case1):
        """ sos卡号关键词查询--查询1001设备 """
        url = f"{base_url}/api/monitor/alarms"
        payload = {
            "addr": case1["addr"],
            "page": case1["page"],
            "pageSize": case1["pageSize"]
        }
        res = BaseRequest().send_request(method="get", url=url, params=payload, headers=auth_headers)
        code = jsonpath.JSONPath("$.code").parse(res.json())[0]

        if code == 0:

            addrs = jsonpath.JSONPath("$.data.items[*].addr").parse(res.json())  # 提取一个addrs列表
            total = jsonpath.JSONPath("$.data.total").parse(res.json())[0]

            if addrs:
                assert addr_ids[0] in addrs #校验1001是否存在于列表中
            else:
                assert total == 0

        else:
            # 账号或密码不能为空的情况处理
            assert code == case1["expected"]["code"]
            assert case1["expected"]["error_msg"] == res.json()["msg"]
            assert case1["expected"]["code"] == res.json()["code"]

    @pytest.mark.parametrize("case2", test_data[2:3])
    def test_get_sos_history_info(self, base_url, auth_headers, addr_ids, case2):
        """ 设备历史报警信息查询 --1001设备--存在报平安消息 """
        url = f"{base_url}/api/monitor/alarms/{addr_ids[0]}"
        payload = {
            "addr": case2["addr"],
            "page": case2["page"],
            "pageSize": case2["pageSize"]
        }
        res = BaseRequest().send_request(method="get", url=url, params=payload, headers=auth_headers)
        code = jsonpath.JSONPath("$.code").parse(res.json())[0]

        if code == 0:
            # 断言成功情况
            handleResult = str(jsonpath.JSONPath("$.data.items[*].handleResult").parse(res.json()))
            assert "收到平安消息，系统自动处理" in handleResult


        else:
            #断言失败
            assert code == case2["expected"]["code"]
            assert case2["expected"]["error_msg"] == res.json()["msg"]
            assert case2["expected"]["code"] == res.json()["code"]

    def test_handle_sos_info(self, base_url, auth_headers, handle_id):
        """ 处理设备的历史报警信息 --1002设备"""
        url = f"{base_url}/api/monitor/alarms/{handle_id}"

        payload = {
            "id": handle_id,
            "handleResult": "手动处理"
        }

        res = BaseRequest().send_request(method="put", url=url, params=payload, headers=auth_headers)
        code = jsonpath.JSONPath("$.code").parse(res.json())[0]
        msg = jsonpath.JSONPath("$.msg").parse(res.json())[0]

        if code == 0:
            assert msg == "成功"

    time.sleep(5)

    def test_delete_sos_history_info(self, base_url, auth_headers, addr_ids, alarm_ids):
        """ 删除设备的历史报警信息 --1002设备 """
        url = f"{base_url}/api/monitor/alarms/batch/delete/{addr_ids[1]}"
        # 将列表中的元素转换成字符串，列表推导式
        alarm_ids_str = [str(id) for id in alarm_ids]
        payload = {
            "alarmIds": alarm_ids_str
        }

        res = BaseRequest().send_request(method="delete", url=url, json=payload, headers=auth_headers)
        code = jsonpath.JSONPath("$.code").parse(res.json())[0]
        msg = jsonpath.JSONPath("$.msg").parse(res.json())[0]

        if code == 0:
            assert msg == "成功"

    @pytest.mark.parametrize("case3", test_data[3:])
    def test_batch_handle_sos_info(self, base_url, auth_headers,case3):
        """ 处理设备的历史报警信息 --1003设备"""
        url = f"{base_url}/api/monitor/alarms/batch-handle"

        payload = {
            "alarmTypes": case3["alarmTypes"],
            "handleResult": case3["handleResult"]
        }

        res = BaseRequest().send_request(method="put", url=url, json=payload, headers=auth_headers)
        code = jsonpath.JSONPath("$.code").parse(res.json())[0]

        if code == 0:
            assert code == case3["expected"]["code"]

        else:
            assert case3["expected"]["error_msg"] == res.json()["msg"]
            assert case3["expected"]["code"] == res.json()["code"]


































