import math
import random
import struct


class LocationGenerator:
    """
    极简位置生成器
    生成 loc1_hex_lon, loc1_hex_lat 等变量
    """

    def __init__(self):
        # 固定起点（黄埔纳金产业园，GCJ02坐标系）
        self.center_lat = 23.170439
        self.center_lon = 113.466203
        self.interval_meters = 10.0
        self.variables = {}

    def _gcj02_to_wgs84(self, lng: float, lat: float):
        """简化的坐标转换"""
        return lng - 0.0065, lat - 0.006

    def _to_hex(self, lon: float, lat: float):
        """坐标转16进制"""
        lon_int = int(lon * 1e6)
        lat_int = int(lat * 1e6)
        packed = struct.pack('>ii', lon_int, lat_int)
        hex_str = packed.hex().upper()
        return hex_str[:8], hex_str[8:]

    def generate(self, num_points: int = 6):
        """
        生成坐标点变量

        Args:
            num_points: 生成点数，默认6个

        Returns:
            变量字典，包含 loc1_hex_lon, loc1_hex_lat, ..., loc6_hex_lon, loc6_hex_lat
        """
        self.variables.clear()

        # 转换为WGS84起点
        start_lon, start_lat = self._gcj02_to_wgs84(self.center_lon, self.center_lat)

        # 随机方向
        angle = random.uniform(0, 2 * math.pi)

        # 计算偏移
        lon_offset = (self.interval_meters * math.sin(angle)) / (111320.0 * math.cos(math.radians(start_lat)))
        lat_offset = (self.interval_meters * math.cos(angle)) / 110574.0

        # 生成点
        for i in range(num_points):
            point_num = i + 1
            wgs_lon = start_lon + lon_offset * point_num
            wgs_lat = start_lat + lat_offset * point_num

            # 格式化为6位小数
            wgs_lon_str = f"{wgs_lon:.6f}"
            wgs_lat_str = f"{wgs_lat:.6f}"

            hex_lon, hex_lat = self._to_hex(wgs_lon, wgs_lat)

            # 保存变量
            self.variables[f"loc{point_num}_hex_lon"] = hex_lon
            self.variables[f"loc{point_num}_hex_lat"] = hex_lat
            self.variables[f"loc{point_num}_hex"] = hex_lon + hex_lat
            self.variables[f"loc{point_num}_wgs_lon_str"] = wgs_lon_str
            self.variables[f"loc{point_num}_wgs_lat_str"] = wgs_lat_str

        return self.variables


# # ================== 使用示例 ==================
#
# # 1. 基本使用
# gen = LocationGenerator()
# vars = gen.generate()  # 生成6个点
#
# print("生成的变量:")
# print(f"loc1_hex_lon: {vars['loc1_hex_lon']}")
# print(f"loc1_hex_lat: {vars['loc1_hex_lat']}")
# print(f"loc6_hex_lon: {vars['loc6_hex_lon']}")
# print(f"loc6_hex_lat: {vars['loc6_hex_lat']}")
#
# # 2. 在API中使用
# content = f"1300030E813918{vars['loc6_hex_lon']}{vars['loc6_hex_lat']}0024000001..."
# print(f"\n通信content: {content[:50]}...")
#
# # 3. 生成自定义数量
# gen2 = LocationGenerator()
# vars_10 = gen2.generate(num_points=10)
# print(f"\n生成10个点的loc10_hex_lon: {vars_10.get('loc10_hex_lon')}")
#
# # 4. 使用属性访问
# print(f"\n通过属性访问:")
# print(f"gen.loc6_hex_lon: {gen.loc6_hex_lon}")
# print(f"gen.loc6_hex_lat: {gen.loc6_hex_lat}")
#
#
# # ================== 最简化的pytest使用示例 ==================
#
# # 方法1：直接在测试用例中创建
# def test_api_direct():
#     """直接在测试中创建生成器"""
#     gen = LocationGenerator()
#     vars = gen.generate()
#
#     # 使用变量
#     payload = {
#         "commInfos": [{
#             "content": f"1300030E813918{vars['loc6_hex_lon']}{vars['loc6_hex_lat']}0024000001..."
#         }]
#     }
#     print(f"测试使用的hex: lon={vars['loc6_hex_lon']}, lat={vars['loc6_hex_lat']}")
#     return payload


