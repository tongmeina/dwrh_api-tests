import datetime
import jsonpath
import pytest
from common.requests_util import BaseRequest

def get_current_time():
    """获取当前时间，格式：2024-01-15 14:30:45"""
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_today_start_time():
    """获取当天起始时间，格式：2024-01-15 00:00:00"""
    return datetime.datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).strftime("%Y-%m-%d %H:%M:%S")

def get_today_end_time():
    """获取当天结束时间，格式：2024-01-15 23:59:59"""
    return datetime.datetime.now().replace(hour=23, minute=59, second=59, microsecond=999999).strftime("%Y-%m-%d %H:%M:%S")

def get_today_date():
    """获取当前时间，格式：2024-01-15 """
    return datetime.datetime.now().strftime("%Y-%m-%d")

#设备轨迹查询 fixture，返回第一个轨迹点的时间
@pytest.fixture(scope="class")
def local_time(base_url, auth_headers, addr_ids):
    """ 使用 fixture 的名称作为参数名 """
    startTimeStr = get_today_start_time()
    endTimeStr = get_today_end_time()
    todaytimeStr = get_today_date()

    # 构建请求参数
    payload = {
        "addr" : addr_ids[0],
        "startTimeStr": startTimeStr,
        "endTimeStr": endTimeStr,
        "level":18
    }

    # 发送请求
    url = f"{base_url}/api/monitor/locations/track"
    res = BaseRequest().send_request(method="get", url=url, params=payload, headers=auth_headers)
    local_time = jsonpath.JSONPath("$.data.locs[*].time").parse(res.json())[0]
    print("第一个坐标点：" + local_time)
    assert todaytimeStr in local_time
    return local_time

@pytest.mark.second
class Test_del_localinfo:

    #删除单个轨迹点
    def test_del_single_local(self, base_url, auth_headers, addr_ids, local_time):

        # 构建请求参数
        payload = {
            "addr" : addr_ids[0],
            "time": local_time
        }

        # 发送请求
        url = f"{base_url}/api/monitor/locations/delete"
        res = BaseRequest().send_request(method="delete", url=url, params=payload, headers=auth_headers)
        msg = jsonpath.JSONPath("$.msg").parse(res.json())[0]
        assert msg == "成功"

    #删除某个设备的所有轨迹点
    def test_del_all_local(self, base_url, auth_headers, addr_ids, groupid1):

        # 发送请求
        url = f"{base_url}/api/monitor/groups/{groupid1}/terminals/{addr_ids[0]}"
        res = BaseRequest().send_request(method="delete", url=url, headers=auth_headers)
        msg = jsonpath.JSONPath("$.msg").parse(res.json())[0]
        assert msg == "成功"
























