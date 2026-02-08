import random
import string

import jsonpath
import pytest

from common.requests_util import BaseRequest
from common.yaml_util import read_yaml


def generate_random_addr():
    """生成随机卡号（4位数字，第一位不为0）"""
    first_digit = random.choice(string.digits[1:])  # 1-9
    rest_digits = ''.join(random.choice(string.digits) for _ in range(3))
    return first_digit + rest_digits


class Test_add_devices:
        #单个设备添加
        test_data = read_yaml("./yaml/test_adddevices.yaml")["add_device_case"]

        @pytest.mark.parametrize("case1", test_data[:])
        def test_add_devices(self, base_url, auth_headers, case1, groupid1, addr_ids, device_manager):
            casse_name = case1.get("name", "")
            keywords1 = ["设备添加成功", "设备添加失败_备注不能大于15个字符"]
            keywords2 = ["设备添加失败_设备已存在"]

            #获取全局分组ID
            case1["groupId"] = groupid1

            #设置随机卡号
            if any(keyword in casse_name for keyword in keywords1):
                case1["addr"] = generate_random_addr()
            if any(keyword in casse_name for keyword in keywords2):
                case1["addr"] = addr_ids[0]
            url = f"{base_url}/api/monitor/groups/{groupid1}/terminals"

            # 直接从 case1 中获取 gatewayParam，如果没有则使用空字典
            gatewayParam = case1.get("gatewayParam", {})
            payload = {
                "addr": case1["addr"],
                "remark": case1["remark"],
                "groupId": case1["groupId"],
                "terminalType": case1["terminalType"],
                "useScope": case1["useScope"],
                "fromAddr": case1["fromAddr"],
                "trackColor": case1["trackColor"],
                "trackSize": case1["trackSize"],
                "editTitle": case1["editTitle"],
                "groupCallNumber": case1["groupCallNumber"],
                "ipAddress": case1["ipAddress"],
                "gatewayParam": gatewayParam,
                "fieldJson":case1["fieldJson"]
            }
            res = BaseRequest().send_request(method="post", url=url, json=payload, headers=auth_headers)
            code = jsonpath.JSONPath("$.code").parse(res.json())[0]

            # 保存设备信息到全局管理器（只有在添加成功时）
            if code == 0:
                try:
                    # 添加设备信息
                    device_info = {
                        "addr": case1["addr"],
                        "terminal_type": case1["terminalType"],
                        "remark": case1["remark"],
                        "use_scope": case1["useScope"],
                        "test_case": casse_name
                    }

                    # 添加到全局管理器
                    device_manager.add_device(device_info)

                except (IndexError, KeyError) as e:
                    print(f"无法提取设备ID: {e}")

                # 断言成功情况
                assert code == case1["expected"]["code"]

            else:
                # 分组为空或分组字符长度异常
                assert code == case1["expected"]["code"]
                assert case1["expected"]["error_msg"] == res.json()["msg"]
                assert case1["expected"]["code"] == res.json()["code"]

        # Excel批量添加设备测试用例
        test_excel_data = read_yaml("./yaml/test_Exceladd_devices.yaml")["add_device_excel_case"]
        @pytest.mark.parametrize("case2", test_excel_data[:])
        def test_addexcel_devices(self, base_url, auth_headers, case2, device_manager):
            file_path = r"C:\Users\33606\Desktop\测试数据\import-device-template.xlsx"
            # 以二进制模式读取文件
            with open(file_path, 'rb') as file:
                files = {
                    'importFile': (
                        'import-device-template.xlsx',  # 文件名
                        file,  # 文件对象
                        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'  # MIME类型
                    )}
                case2["importFile"] = file
                payload = {
                    "type": case2["type"]
                }
                url = f"{base_url}/api/monitor/terminals/batch/import"
                res = BaseRequest().send_request(method="post", url=url, data=payload, files=files, headers=auth_headers)
                code = jsonpath.JSONPath("$.code").parse(res.json())[0]
                adders = jsonpath.JSONPath("$.data.addedTerminals[*].addr").parse(res.json())
                terminalType = jsonpath.JSONPath("$.data.addedTerminals[*].type").parse(res.json())
                remark = jsonpath.JSONPath("$.data.addedTerminals[*].remark").parse(res.json())
                useScope = jsonpath.JSONPath("$.data.addedTerminals[*].scope").parse(res.json())

                print(adders)
                if code == 0:
                    # 断言成功情况
                    assert code == case2["expected"]["code"]
                    # 检查是否有成功添加的设备
                if adders and len(adders) > 0:
                    # 遍历每个设备地址，分别创建设备信息
                    for i, addr in enumerate(adders):
                        try:
                            # 为每个设备创建独立的信息
                            device_info = {
                                "addr": addr,
                                "terminal_type": terminalType[i] if i < len(terminalType) else None,
                                "remark": remark[i] if i < len(remark) else None,
                                "use_scope": useScope[i] if i < len(useScope) else None,
                                "test_case": case2["name"],
                            }

                            # 添加到全局设备管理器
                            device_manager.add_device(device_info)
                        except (IndexError, KeyError) as e:
                            print(f"无法提取设备ID: {e}")
                else:
                    # 分组为空或分组字符长度异常
                    assert code == case2["expected"]["code"]
                    assert case2["expected"]["error_msg"] == res.json()["msg"]
                    assert case2["expected"]["code"] == res.json()["code"]

        #手动批量添加设备
        test_data = read_yaml("./yaml/test_bathadd_devices.yaml")["add_device_Manually_case"]

        @pytest.mark.parametrize("case3", test_data[:])
        def test_bath_add_devices(self, base_url, auth_headers, case3, groupid1, device_manager):
            casse_name = case3.get("name", "")
            keywords1 = ["手动成功添加"]
            keywords2 = ["重复添加列表不存在的设备"]

            # 获取全局分组ID
            case3["groupId"] = groupid1
            # 如果是特定测试用例，生成随机addr
            if any(keyword in casse_name for keyword in keywords1):
                # 检查item是否存在且是列表
                if "item" in case3 and isinstance(case3["item"], list):
                    # 方法1: 遍历列表，直接修改addr
                    for item in case3["item"]:
                        if isinstance(item, dict) and "addr" in item:
                            item["addr"] = generate_random_addr()
                        else:
                            break

            if any(keyword in casse_name for keyword in keywords2):
                # 检查item是否存在且是列表
                if "item" in case3 and isinstance(case3["item"], list):
                    #定义一个随机变量，供循环重复取值
                    random_addr = generate_random_addr()
                    # 方法1: 遍历列表，直接修改addr
                    for item in case3["item"]:
                        if isinstance(item, dict) and "addr" in item:
                            item["addr"] = random_addr
                        else:
                            break

            url = f"{base_url}/api/monitor/groups/{groupid1}/terminals/batch"
            payload = {
                "groupId": case3["groupId"],
                "item": case3["item"],
                "useScope": case3["useScope"],
                "terminalType": case3["terminalType"]
            }
            res = BaseRequest().send_request(method="post", url=url, json=payload, headers=auth_headers)

            #提取设备信息
            adders = jsonpath.JSONPath("$.data.addedTerminals[*].addr").parse(res.json())
            terminalType = jsonpath.JSONPath("$.data.addedTerminals[*].type").parse(res.json())
            remark = jsonpath.JSONPath("$.data.addedTerminals[*].remark").parse(res.json())
            useScope = jsonpath.JSONPath("$.data.addedTerminals[*].scope").parse(res.json())

            #提取断言信息
            code = jsonpath.JSONPath("$.code").parse(res.json())[0]
            failedTerminals = jsonpath.JSONPath("$.data.failedTerminals[*].errorMsg").parse(res.json())
            hasFailed_value  = jsonpath.JSONPath("$.data.hasFailed").parse(res.json())


            # hasFailed_value准换成布尔值
            has_failed = bool(hasFailed_value and str(hasFailed_value[0]).lower() == 'false')


            print(adders)

            if code == 0:
                if has_failed:
                    # 断言成功情况
                    assert code == case3["expected"]["code"]
                # 检查是否有成功添加的设备
                if adders and len(adders) > 0:
                    # 遍历每个设备地址，分别创建设备信息
                    for i, addr in enumerate(adders):
                        try:
                            # 为每个设备创建独立的信息
                            device_info = {
                                "addr": addr,
                                "terminal_type": terminalType,
                                "remark": remark,
                                "use_scope": useScope,
                                "test_case": case3["name"],
                            }

                            # 添加到全局设备管理器
                            device_manager.add_device(device_info)
                        except (IndexError, KeyError) as e:
                            print(f"无法提取设备ID: {e}")
                else:
                    assert  case3["expected"]["error_msg"] in failedTerminals
            else:
                # 分组为空或分组字符长度异常
                assert code == case3["expected"]["code"]
                assert case3["expected"]["error_msg"] == res.json()["msg"]
                assert case3["expected"]["code"] == res.json()["code"]






