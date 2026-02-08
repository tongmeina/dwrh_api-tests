import time

import jsonpath
import pytest

from common.requests_util import BaseRequest
from common.yaml_util import read_yaml

@pytest.fixture(scope="class")
def mgs_ok_id(base_url,auth_headers, addr_ids):
    """ 获取1001设备的msgid，用于消息处理"""
    mgs_ok_id = []
    for addr in addr_ids[0],addr_ids[3]:
        url = f"{base_url}/api/monitor/ok-msgs"
        payload = {
            "addr": addr,
            "page": "",
            "pageSize": ""
        }
        res = BaseRequest().send_request(method="get", url=url, params=payload, headers=auth_headers)
        mgs_ok_ids = jsonpath.JSONPath("$.data.items[*].msgId").parse(res.json())

        if mgs_ok_ids:
            mgs_ok_id.extend(mgs_ok_ids if isinstance(mgs_ok_ids, list) else [mgs_ok_ids])
    return mgs_ok_id


class Test_ok_info:

    """ ok信息增删改查  """
    test_data= read_yaml("./yaml/test_ok_info.yaml")["ok_info_manager_case"]
    @pytest.mark.parametrize("case1", test_data[:2])
    def test_get_ok_info(self, base_url, auth_headers, addr_ids, case1):
        """ ok卡号关键词查询 """
        url = f"{base_url}/api/monitor/ok-msgs"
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
                # 校验1001是否存在于列表中
                assert addr_ids[0] in addrs
            else:
                #校验关键词搜索结果为0
                assert total == 0

        else:
            assert code == case1["expected"]["code"]
            assert case1["expected"]["error_msg"] == res.json()["msg"]
            assert case1["expected"]["code"] == res.json()["code"]

    def test_mark_ok_info(self, base_url, auth_headers, mgs_ok_id):
        """ ok单条标记已读 """
        url = f"{base_url}/api/monitor/ok-msgs/mark"
        payload = {
            "okMsgIds": mgs_ok_id[0]
        }
        res = BaseRequest().send_request(method="put", url=url, json=payload, headers=auth_headers)
        code = jsonpath.JSONPath("$.code").parse(res.json())[0]
        msg = jsonpath.JSONPath("$.msg").parse(res.json())[0]
        if code == 0:
            assert "成功" == msg

    time.sleep(5)

    def test_all_mark_ok_info(self, base_url, auth_headers, mgs_ok_id):
        """ ok全部标记已读 """
        url = f"{base_url}/api/monitor/ok-msgs/mark/all"
        payload = {
            "okMsgIds": ""
        }
        res = BaseRequest().send_request(method="put", url=url, json=payload, headers=auth_headers)
        code = jsonpath.JSONPath("$.code").parse(res.json())[0]
        msg = jsonpath.JSONPath("$.msg").parse(res.json())[0]
        okNum = jsonpath.JSONPath("$.data.okNum").parse(res.json())[0]

        if code == 0:
            assert "成功" == msg
            assert okNum == 0


    time.sleep(5)

    def test_delete_ok_info(self, base_url, auth_headers, mgs_ok_id):
        """ ok-1001+1004全部报平安消息批量删除 """
        url = f"{base_url}/api/monitor/ok-msgs/batch/delete"
        okMsgIds = [str(id) for id in mgs_ok_id]
        payload = okMsgIds

        res = BaseRequest().send_request(method="delete", url=url, json=payload, headers=auth_headers)
        code = jsonpath.JSONPath("$.code").parse(res.json())[0]
        msg = jsonpath.JSONPath("$.msg").parse(res.json())[0]

        if code == 0:
            assert "成功" == msg



































