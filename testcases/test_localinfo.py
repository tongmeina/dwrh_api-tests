# 在接口测试用例中使用
import datetime
import time
import pytest

from common.CoordinateConverter import LocationGenerator
from common.requests_util import BaseRequest


def get_current_time():
    """获取当前时间，格式：2024-01-15 14:30:45"""
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def print_location_info(vars, location_num):
    """打印位置信息的通用函数"""
    print(f"测试使用的hex: lon={vars[f'loc{location_num}_hex_lon']}, lat={vars[f'loc{location_num}_hex_lat']}")
    print(f"测试使用的WGS84: lon={vars[f'loc{location_num}_wgs_lon_str']}, lat={vars[f'loc{location_num}_wgs_lat_str']}")


@pytest.mark.first
class Test_localinfo:
    """通信消息类"""

    def test_sos_info(self, base_url, auth_headers, addr_ids):
        """13协议-设备给平台报警"""
        for key in addr_ids[:3]:
            gen = LocationGenerator()
            vars = gen.generate(num_points=2)
            current_time = get_current_time()

            # 构建请求参数
            SOS_first_location = {
                "commInfos": [
                    {
                        "commTime": "",
                        "content": f"1300030E813918{vars['loc1_hex_lon']}{vars['loc1_hex_lat']}0024000001CED2C3D4C2B7C1CBA3ACC7EBC7F3B0EFD6FAA1A3",
                        "fromAddr": key,
                        "time": current_time,
                        "toAddr": "110110110"
                    }
                ],
                "receipts": [
                    {
                        "fromAddr": "string",
                        "msg": "string",
                        "msgId": "string",
                        "sendTime": "string",
                        "status": 0,
                        "toAddr": "string"
                    }
                ]
            }
            # 延迟5秒
            print("等待5秒...")
            time.sleep(5)
            current_time = get_current_time()

            payload2 = {
                "commInfos": [
                    {
                        "commTime": "",
                        "content": f"1300030E813918{vars['loc2_hex_lon']}{vars['loc2_hex_lat']}0024000001CED2C3D4C2B7C1CBA3ACC7EBC7F3B0EFD6FAA1A3",
                        "fromAddr": key,
                        "time": current_time,
                        "toAddr": "110110110"
                    }
                ],
                "receipts": [
                    {
                        "fromAddr": "string",
                        "msg": "string",
                        "msgId": "string",
                        "sendTime": "string",
                        "status": 0,
                        "toAddr": "string"
                    }
                ]
            }

            # 发送请求
            url = f"{base_url}/api/datas/bd"
            BaseRequest().send_request(method="post", url=url, json=SOS_first_location, headers=auth_headers)
            # 打印第二个坐标点信息
            print("=== 位置点1信息 ===")
            print_location_info(vars, 1)  # 调用打印函数，传入vars和坐标点编号2

            # 延迟5秒
            print("等待10秒...")
            time.sleep(10)

            BaseRequest().send_request(method="post", url=url, json=payload2, headers=auth_headers)

            # 打印第二个坐标点信息
            print("=== 位置点2信息 ===")
            print_location_info(vars, 2)  # 调用打印函数，传入vars和坐标点编号2

            # 延迟5秒
            print("等待5秒...")
            time.sleep(5)

    def test_ok_info(self, base_url, auth_headers, addr_ids):
        """14协议-设备给平台报平安"""
        # 定义要处理的地址和循环次数
        address_loops = [
            (addr_ids[0], 2),  # addr_ids[0] 循环2次
            (addr_ids[3], 1)  # addr_ids[3] 循环1次
        ]

        for address, loop_count in address_loops:
            for i in range(loop_count):
                print(f"\n=== 地址 {address} 第 {i + 1}/{loop_count} 次执行 ===")

                gen = LocationGenerator()
                vars = gen.generate(num_points=1)
                current_time = get_current_time()

                # 构建请求参数
                payload = {
                    "commInfos": [
                        {
                            "commTime": "",
                            "content": f"1400000315CDB0DE{vars['loc1_hex_lon']}{vars['loc1_hex_lat']}0034CED2D2D1C6BDB0B2B5BDB4EFA3ACC7EBB7C5D0C4A3A1",
                            "fromAddr": address,
                            "time": current_time,
                            "toAddr": "110110110"
                        }
                    ],
                    "receipts": [
                        {
                            "fromAddr": "string",
                            "msg": "string",
                            "msgId": "string",
                            "sendTime": "string",
                            "status": 0,
                            "toAddr": "string"
                        }
                    ]
                }
                url = f"{base_url}/api/datas/bd"
                BaseRequest().send_request(method="post", url=url, json=payload, headers=auth_headers)

                # 打印坐标点信息
                print("=== OK-位置点1信息 ===")
                print_location_info(vars, 1)

                # 如果不是最后一次，则延迟10秒
                if not (address == addr_ids[3] and i == loop_count - 1):
                    print("等待10秒...")
                    time.sleep(10)





















