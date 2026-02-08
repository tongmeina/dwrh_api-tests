
import jsonpath
import pytest
from common.common_data import  get_current_datetime
from common.requests_util import BaseRequest
from common.yaml_util import read_yaml



# 1、通过使用类属性共享 group_id
# 2、通过 Fixture 传递 group_id（pytest推荐方式）
# 3、动态修改测试数据（适合数据驱动场景）
class Test_groupAPI:
    group_id = None
    # 添加分组接口（类的实例方法）
    test_data = read_yaml("./yaml/test_group.yaml")["add_group_case"]
    @pytest.mark.parametrize("case1", test_data[:3])
    def test_addgroup(self, base_url, auth_headers, case1):
        if case1.get("name") == "分组添加成功":
            # 修改groupName字段
            case1["groupName"] = get_current_datetime()
        url = f"{base_url}/api/monitor/groups"
        payload = {
            "groupName": case1["groupName"]
        }
        res = BaseRequest().send_request(method="post", url=url, params=payload,headers=auth_headers)
        code = jsonpath.JSONPath("$.code").parse(res.json())[0]
        if code == 0:
            # 成功情况处理
            Test_groupAPI.group_id = jsonpath.JSONPath("$.data.id").parse(res.json())[0]
            print("分组添加成功GroupID: ", Test_groupAPI.group_id)
            assert code == case1["expected"]["code"]
            # 断言成功情况
            assert code == case1["expected"]["code"]
        else:
            # 分组为空或分组字符长度异常
            assert code == case1["expected"]["code"]
            assert case1["expected"]["error_msg"] == res.json()["msg"]
            assert case1["expected"]["code"] == res.json()["code"]

# 编辑分组接口（类的实例方法）
    @pytest.mark.parametrize("case2", test_data[3:4])
    def test_editgroup(self, base_url, auth_headers, case2):
        if case2.get("name") == "分组编辑成功":
            case2["groupID"] = Test_groupAPI.group_id
            case2["groupName"] = "编辑之后" + get_current_datetime()
        url = f"{base_url}/api/monitor/groups/" + case2["groupID"]
        payload = {
            "groupName": case2["groupName"]
        }
        res = BaseRequest().send_request(method="put", url=url, params=payload, headers=auth_headers)
        code = jsonpath.JSONPath("$.code").parse(res.json())[0]

        if code == 0:
            # 成功情况处理
            print("分组编辑成功")
            # 断言成功情况
            assert code == case2["expected"]["code"]
        else:
            # 分组为空或分组字符长度异常
            assert code == case2["expected"]["code"]
            assert case2["expected"]["error_msg"] == res.json()["msg"]
            assert case2["expected"]["code"] == res.json()["code"]

# 删除分组
    @pytest.mark.parametrize("case3", test_data[4:7])
    def test_delegroup(self, base_url, auth_headers, case3, groupid1):
        casse_name = case3.get("name", "")
        keywords1 = ["分组删除成功-分组不存在设备"]
        keywords2 = ["分组删除失败-分组存在设备"]
        if any(keyword in casse_name for keyword in keywords1):
            case3["groupID"] = Test_groupAPI.group_id
        if any(keyword in casse_name for keyword in keywords2):
            case3["groupID"] = groupid1
        url = f"{base_url}/api/monitor/groups/" + case3["groupID"]
        payload = {
            "id": case3["groupID"]
        }
        res = BaseRequest().send_request(method="delete", url=url, params=payload, headers=auth_headers)
        code = jsonpath.JSONPath("$.code").parse(res.json())[0]

        if code == 0:
            # 成功情况处理
            print("分组删除成功")
            # 断言成功情况
            assert code == case3["expected"]["code"]
        else:
            # 分组不存在
            assert code == case3["expected"]["code"]
            assert case3["expected"]["error_msg"] == res.json()["msg"]
            assert case3["expected"]["code"] == res.json()["code"]

#分组排序
    @pytest.mark.parametrize("case4", test_data[8:9])
    def test_ordergroup(self, base_url, auth_headers, case4, groupid1, groupid2):
        if case4.get("name") == "分组排序正常":
            case4["groupIds"] = f"{groupid1},{groupid2},1，25"
        url = f"{base_url}/api/monitor/groups"
        payload = {
            "groupIds": case4["groupIds"]
        }
        res = BaseRequest().send_request(method="put", url=url, json=payload, headers=auth_headers)
        code = jsonpath.JSONPath("$.code").parse(res.json())[0]

        if code == 0:
            #分组正常排序，测试分组1默认置顶
            assert code == case4["expected"]["code"]
        else:
            # 分组id为空
            assert code == case4["expected"]["code"]
            assert case4["expected"]["error_msg"] == res.json()["msg"]
            assert case4["expected"]["code"] == res.json()["code"]

#移动分组
    @pytest.mark.parametrize("case5", test_data[10:])
    def test_movegroup(self, base_url, auth_headers, case5, device_manager, groupid2, addr_ids):

        #将device_manager列表中的设备ID依次读取组成字符串
        device_ids = [str(device.get("addr", "")) for device in device_manager.devices]

        #将1001,1002,1003,1004addr_ids拼接至device_ids形成一个新数组
        addr_ids_str = [str(addr) for addr in addr_ids]
        all_devices_ids = device_ids + addr_ids_str
        addrs_string = ",".join(all_devices_ids)

        case5["addrs"] = addrs_string
        if case5.get("name") == "移动分组成功":
            case5["newGroupId"] = groupid2

        url = f"{base_url}/api/monitor/terminals/batch/move-group"
        payload = {
            "addrs": case5["addrs"],
            "newGroupId" : case5["newGroupId"]
        }

        res = BaseRequest().send_request(method="put", url=url, json=payload, headers=auth_headers)
        code = jsonpath.JSONPath("$.code").parse(res.json())[0]

        if code == 0:
            #将所有添加的设备由分组1移动到分组2
            assert code == case5["expected"]["code"]
        else:
            # 分组id为空
            assert code == case5["expected"]["code"]
            assert case5["expected"]["error_msg"] == res.json()["msg"]
            assert case5["expected"]["code"] == res.json()["code"]




