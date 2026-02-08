import time

import jsonpath
import pytest
from common.requests_util import BaseRequest
@pytest.mark.last
class Test_cleardata:
        #删除全局设备
        def test_del_devices1(self, base_url, auth_headers, addr_ids):
            for addr in addr_ids:
                url = f"{base_url}/api/monitor/terminals/batch"
                payload = {
                    "addrs": addr,
                    "terminalType": "PD20",
                    "useScope": "PERSONNEL"
                }
                res = BaseRequest().send_request(method="delete", url=url, json=payload, headers=auth_headers)
                code = jsonpath.JSONPath("$.code").parse(res.json())[0]
                if code == 0:
                    # 断言成功情况
                    assert res.json()["msg"] == "成功"

        #删除单个添加的设备
        def test_delete_all_devices_loop(self, base_url, auth_headers, device_manager):
            """循环删除全局管理器中的所有设备"""
            if not device_manager.devices:
                print("📭 没有设备需要删除")
                return

            print(f"🗑️ 准备删除所有 {len(device_manager.devices)} 个设备")
            # 使用副本遍历，避免修改原列表时的问题
            for device in device_manager.devices[:]:
                device_addr = device["addr"]
                device_terminalType = device["terminal_type"]
                device_useScope = device["use_scope"]

                print(f"正在删除设备: {device_addr}")

                # 调用删除接口
                url = f"{base_url}/api/monitor/terminals/batch"
                payload = {
                    "addrs": device_addr,
                    "terminalType": device_terminalType,
                    "useScope": device_useScope
                }
                res = BaseRequest().send_request(method="delete", url=url, json=payload, headers=auth_headers)
                code = jsonpath.JSONPath("$.code").parse(res.json())[0]
                if code == 0:
                    # 断言成功情况
                    assert res.json()["msg"] == "成功"
                    # 从原列表中移除已删除的设备
                    device_manager.devices.remove(device)
                    print(f"✅ 删除成功: {device_addr}")
                else:
                    print(f"❌ 删除失败: {device_addr}, 响应: {res.text}")

            print(f"删除完成，剩余设备: {len(device_manager.devices)}")

        # 删除全局分组
        def test_del_groups(self, base_url, auth_headers, groupid1, groupid2):

            groups = [groupid1, groupid2]

            for groupid in groups:

                url = f"{base_url}/api/monitor/groups/{groupid}"
                payload = {
                    "id": groupid
                }
                res = BaseRequest().send_request(method="delete", url=url, params=payload, headers=auth_headers)
                code = jsonpath.JSONPath("$.code").parse(res.json())[0]
                if code == 0:
                    # 断言成功情况
                    assert res.json()["msg"] == "成功"














