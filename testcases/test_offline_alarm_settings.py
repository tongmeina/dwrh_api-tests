import jsonpath
import pytest

from common.requests_util import BaseRequest
from common.yaml_util import read_yaml


@pytest.fixture(scope="class")
def offline_alarm_setting_id(base_url, auth_headers):
    """获取离线报警设置ID"""
    url = f"{base_url}/api/monitor/offline-alarm-settings"
    params = {}
    res = BaseRequest().send_request(method="get", url=url, params=params, headers=auth_headers)
    code = jsonpath.JSONPath("$.code").parse(res.json())[0]
    
    if code == 0:
        # 提取第一个离线报警设置的ID
        ids = jsonpath.JSONPath("$.data[*].id").parse(res.json())
        if ids and len(ids) > 0:
            return str(ids[0])
    # 如果获取失败，返回默认值
    return "1"


class Test_offline_alarm_settings:
    """离线报警设置更新测试"""

    test_data = read_yaml("./yaml/test_offline_alarm_settings.yaml")["offline_alarm_settings_case"]

    @pytest.mark.parametrize("case", test_data)
    def test_update_offline_alarm_settings(self, base_url, auth_headers, offline_alarm_setting_id, case):
        """更新离线报警设置"""
        # 当前ID默认使用1
        setting_id = case.get("id")
        url = f"{base_url}/api/monitor/offline-alarm-settings/{setting_id}"
        
        # 构建请求参数：从测试用例中提取需要的参数
        param_names = ["createAlarm", "interval"]

        # 只添加测试用例中存在的参数
        params = {}
        for param_name in param_names:
            if param_name in case:
                params[param_name] = case[param_name]
        
        # 发送请求
        res = BaseRequest().send_request(method="put", url=url, json=params, headers=auth_headers)
        code = jsonpath.JSONPath("$.code").parse(res.json())[0]
        
        if code == 0:
            # 断言成功情况
            assert code == case["expected"]["code"]
            if "success_msg" in case["expected"]:
                msg = jsonpath.JSONPath("$.msg").parse(res.json())[0]
                assert case["expected"]["success_msg"] in msg or msg == "成功"
        else:
            # 断言失败情况
            assert code == case["expected"]["code"]
            if "error_msg" in case["expected"]:
                msg = jsonpath.JSONPath("$.msg").parse(res.json())[0]
                # 允许部分匹配错误消息
                assert case["expected"]["error_msg"] in msg or msg in case["expected"]["error_msg"]
