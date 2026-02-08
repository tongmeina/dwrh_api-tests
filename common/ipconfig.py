import socket
from common.yaml_util import write_yaml,read_yaml
def get_local_ips():
    """获取本机所有IPv4地址（排除回环地址127.0.0.1）"""
    ips = []
    try:
        # 获取主机名
        hostname = socket.gethostname()
        # 获取所有IP地址
        all_ips = socket.gethostbyname_ex(hostname)[2]
        # 过滤IPv4和非回环地址
        ips = [ip for ip in all_ips if not ip.startswith("127.") and '.' in ip]
    except Exception as e:
        print(f"获取IP失败: {e}")
    return ips if ips else ["127.0.0.1"]  # 默认返回回环地址


