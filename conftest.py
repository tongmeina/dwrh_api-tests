from common.ipconfig import get_local_ips
import jsonpath
from common.yaml_util import clear_yaml
from common.requests_util import BaseRequest
import json
import allure
import requests
from urllib.parse import urlparse, parse_qs, parse_qsl
import pytest
from logs import get_logger
import traceback

# 获取测试用例日志器
_test_logger = get_logger(name="test_case", log_level="INFO")


class GlobalData:
    """全局设备数据存储类"""

    def __init__(self):
        self.devices = []  # 存储所有设备信息

    def add_device(self, device_info):
        """添加设备并打印信息"""
        self.devices.append(device_info)

        print("✅ 成功添加设备到全局管理器:")
        for key, value in device_info.items():
            print(f"   - {key}: {value}")
        print(f"   当前设备总数: {len(self.devices)}")

# 创建全局实例
global_device_data = GlobalData()

@pytest.fixture(scope="session")
def device_manager():
    """提供全局设备数据管理器的fixture"""
    return global_device_data

#定义钩子函数
def pytest_addoption(parser):
    parser.addoption(
        "--host",  # 使用单下划线参数名
        action="store",
        default=None,
        help="手动指定测试主机IP"
    )
#配置base_url
def pytest_configure(config):
    # 使用正确的参数名获取命令行选项
    ip = config.getoption("--host") or get_local_ips()[0]
    base_url = f"http://{ip}:9004"
    # 使用带前缀的属性名，并确保与fixture中访问方式一致
    config.doubao_base_url = base_url
    # 确保打印可见（添加flush=True和彩色输出）
    print(f"\n\033[92m[配置] 动态生成的base_url: {base_url}\033[0m", flush=True)

@pytest.fixture(scope="session")
def base_url(pytestconfig):
    """提供动态生成的base_url夹具"""
    # 关键修复：使用一致的属性名
    url = pytestconfig.doubao_base_url
    print(f"\n\033[94m[夹具] 提供的base_url: {url}\033[0m", flush=True)
    return url

@pytest.fixture(scope="session")
def auth_token(base_url):
    """获取并返回全局token"""
    # 调用登录接口
    url = f"{base_url}/api/monitor/web-user/login"
    payload = {
        "account": "admin",
        "password": "7dca5c1c325a964fcfeeab8c60c644c5"
    }
    res = BaseRequest().send_request(method="post", url=url, params=payload)
    print(res.json())
    # 提取token
    token = jsonpath.JSONPath("$.data.token").parse(res.json())[0]
    if not token:
        pytest.fail("登录失败，无法获取token")
    return token

@pytest.fixture(scope="session")
def auth_headers(auth_token):
    """使用全局token生成请求头"""
    return {
        "Authorization": f"{auth_token}",
    }

@pytest.fixture(scope="session")
def groupid1(base_url, auth_headers):
    """获取全局分组id"""
    url = f"{base_url}/api/monitor/groups"
    payload = {
        "groupName": "测试分组1"
    }
    res = BaseRequest().send_request(method="post", url=url, params=payload, headers=auth_headers)
    # 提取groupid1
    group_id1= jsonpath.JSONPath("$.data.id").parse(res.json())[0]
    return group_id1

@pytest.fixture(scope="session")
def groupid2(base_url, auth_headers):
    """获取全局分组id"""
    url = f"{base_url}/api/monitor/groups"
    payload = {
        "groupName": "测试分组2"
    }
    res = BaseRequest().send_request(method="post", url=url, params=payload, headers=auth_headers)
    # 提取groupid2
    group_id2= jsonpath.JSONPath("$.data.id").parse(res.json())[0]
    return group_id2

@pytest.fixture(scope="session")
def addr_ids(base_url, groupid1, auth_headers):
    """设置一个固定设备address"""
    addrs = [1001,1002,1003,1004]
    addr_ids = []
    url = f"{base_url}/api/monitor/groups/{groupid1}/terminals"
    for addr in addrs:
        payload = {
            "addr": addr,
            "remark": f"固定设备ID_{addr}号",
            "groupId": groupid1,
            "terminalType": "PD22",
            "useScope": "PERSONNEL",
            "fromAddr": "",
            "trackColor": "#141323",
            "trackSize": 5,
            "editTitle": "编辑",
            "groupCallNumber": "",
            "ipAddress": "",
            "gatewayParam": {
                "colorCodeId": 1,
                "gid": 0,
                "radioRcvChn": "",
                "radioSndChn": "",
                "radioPower": 0,
                "rxCss": "",
                "txCss": "",
                "width": 0
            },
            "fieldJson": ""
        }
        res = BaseRequest().send_request(method="post", url=url, json=payload, headers=auth_headers)
        # 提取addr
        addr_id = jsonpath.JSONPath("$.data.addr").parse(res.json())
        # 将提取的addr添加到结果列表中
        if addr_id:
            addr_ids.extend(addr_id if isinstance(addr_id, list) else [addr_id])
    return addr_ids

@pytest.fixture(scope="session", autouse=True)
def clear_data_per_session():
    clear_yaml()  # 模块开始前清除
    yield
    # 模块结束后不清除，让同模块内的测试可以共享token

# @pytest.fixture(autouse=True)
# def log_all_requests_and_responses():
#     """全局自动记录所有requests请求和响应"""
#     original_request = requests.Session.request
#
#     def wrapped_request(session, method, url, **kwargs):
#         # 记录请求信息
#         safe_url = urlparse(url)._replace(query="").geturl()  # 隐藏query参数
#         request_info = f"""
#         ======== Request ========
#         Method: {method.upper()}
#         URL: {safe_url}
#         Headers: {kwargs.get('headers', {})}
#         Body: {kwargs.get('json', kwargs.get('data', 'None'))}
#         =========================
#         """
#         allure.attach(request_info.strip(), name="Request", attachment_type=allure.attachment_type.TEXT)
#
#         # 发送请求
#         response = original_request(session, method, url, **kwargs)
#
#         # 记录响应信息
#         response_info = f"""
#         ======== Response ========
#         Status: {response.status_code}
#         Headers: {dict(response.headers)}
#         Body: {response.text}
#         ==========================
#         """
#         allure.attach(response_info.strip(), name="Response", attachment_type=allure.attachment_type.TEXT)
#
#         return response
#
#     # Monkey patch
#     requests.Session.request = wrapped_request
#     yield
#     # 恢复原始方法
#     requests.Session.request = original_request
def sanitize_data(data):
    """过滤敏感信息（如密码/token）"""
    if isinstance(data, dict):
        return {k: "******" if any(s in k.lower() for s in ['pass', 'token', 'auth', 'secret', 'key']) else v
                for k, v in data.items()}
    return data


def parse_query_params(url, params_kwarg):
    """合并URL查询参数和params参数"""
    url_parsed = urlparse(url)
    url_params = dict(parse_qsl(url_parsed.query))

    # 处理requests的params参数（可能为字典或字符串）
    if params_kwarg:
        if isinstance(params_kwarg, dict):
            url_params.update(params_kwarg)
        elif isinstance(params_kwarg, str):
            url_params.update(dict(parse_qsl(params_kwarg)))

    return sanitize_data(url_params)


def extract_body(kwargs):
    """
    分步提取请求body（支持所有格式）
    返回结构:
        {
            "type": "json/form/binary/raw",
            "data": ...  # 实际数据（已过滤敏感信息）
        }
    """
    # 1. 处理JSON请求
    if 'json' in kwargs:
        return {
            "type": "json",
            "data": sanitize_data(kwargs['json'])
        }

    # 2. 处理无body的情况
    if 'data' not in kwargs:
        return None

    data = kwargs['data']

    # 3. 处理dict格式（Form表单）
    if isinstance(data, dict):
        return {
            "type": "form",
            "data": sanitize_data(data)
        }

    # 4. 处理字符串数据（尝试解析为JSON或Form）
    if isinstance(data, (str, bytes)):
        try:
            # 尝试UTF-8解码字节数据
            if isinstance(data, bytes):
                data = data.decode('utf-8')

            # 尝试解析JSON
            try:
                parsed = json.loads(data)
                return {
                    "type": "json",
                    "data": sanitize_data(parsed)
                }
            except json.JSONDecodeError:
                pass

            # 尝试解析Form数据（key=value&key2=value2）
            if 'application/x-www-form-urlencoded' in kwargs.get('headers', {}).get('Content-Type', ''):
                parsed = dict(parse_qsl(data))
                return {
                    "type": "form",
                    "data": sanitize_data(parsed)
                }

        except (UnicodeDecodeError, ValueError):
            pass

        # 最终作为原始数据处理
        return {
            "type": "raw",
            "data": str(data)[:1000]  # 限制长度
        }

    # 5. 处理文件上传
    if 'files' in kwargs:
        return {
            "type": "binary",
            "data": f"File upload: {list(kwargs['files'].keys())}"
        }

    # 6. 未知类型
    return {
        "type": "raw",
        "data": str(data)[:1000]
    }


@pytest.fixture(autouse=True)
def log_all_requests_and_responses():
    """全局自动记录所有请求和响应"""
    original_request = requests.Session.request

    def wrapped_request(session, method, url, **kwargs):
        # ========== 请求记录 ==========
        # 解析查询参数（包含URL和params参数）
        query_params = parse_query_params(url, kwargs.get('params'))

        # 获取原始URL（包含查询参数）
        full_url = url

        request_info = {
            "method": method.upper(),
            "url": full_url,  # 记录完整URL
            "query_params": query_params,  # 结构化查询参数
            "headers": sanitize_data(kwargs.get('headers', {})),
            "body": extract_body(kwargs)  # 请求体参数
        }

        allure.attach(
            json.dumps(request_info, indent=2, ensure_ascii=False),
            name="Request",
            attachment_type=allure.attachment_type.JSON
        )

        # ========== 发送请求 ==========
        response = original_request(session, method, url, **kwargs)

        # ========== 响应记录 ==========
        try:
            resp_body = response.json()
            body_type = "json"
            body_data = sanitize_data(resp_body)
        except ValueError:
            resp_body = response.text[:10000]  # 限制长度
            body_type = "text"
            body_data = resp_body  # 文本数据不过滤（避免误处理）

        response_info = {
            "status": response.status_code,
            "headers": sanitize_data(dict(response.headers)),
            "body": {
                "type": body_type,
                "data": body_data
            },
            "time_ms": response.elapsed.total_seconds() * 1000
        }

        allure.attach(
            json.dumps(response_info, indent=2, ensure_ascii=False),
            name="Response",
            attachment_type=allure.attachment_type.JSON
        )

        return response

    # 替换原始方法
    requests.Session.request = wrapped_request
    yield
    # 恢复原始方法
    requests.Session.request = original_request


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    pytest钩子函数：捕获测试用例的执行结果和错误信息
    用于记录测试用例的运行日志和错误日志
    """
    outcome = yield
    rep = outcome.get_result()
    
    # 获取测试用例信息
    test_name = item.name
    test_file = item.fspath.basename if hasattr(item, 'fspath') else 'unknown'
    test_class = item.cls.__name__ if item.cls else 'None'
    
    # 记录测试开始
    if rep.when == "setup":
        _test_logger.info(f"{'='*60}")
        _test_logger.info(f"测试开始 | 文件: {test_file} | 类: {test_class} | 用例: {test_name}")
        _test_logger.info(f"{'='*60}")
    
    # 记录测试结果
    if rep.when == "call":
        if rep.outcome == "passed":
            _test_logger.info(f"测试通过 | 文件: {test_file} | 类: {test_class} | 用例: {test_name}")
        elif rep.outcome == "failed":
            # 记录失败的详细信息
            _test_logger.error(f"{'='*60}")
            _test_logger.error(f"测试失败 | 文件: {test_file} | 类: {test_class} | 用例: {test_name}")
            
            # 记录失败原因
            if rep.longrepr:
                _test_logger.error(f"失败原因: {rep.longrepr}")
            
            # 记录异常堆栈
            if call.excinfo:
                exc_type = call.excinfo.type.__name__ if call.excinfo.type else "Unknown"
                exc_value = str(call.excinfo.value) if call.excinfo.value else "Unknown"
                _test_logger.error(f"异常类型: {exc_type} | 异常信息: {exc_value}")
                
                # 记录完整堆栈跟踪
                # 使用 pytest 提供的 getrepr() 方法获取格式化的异常信息
                # 注意：call.excinfo.traceback 是 pytest 的 Traceback 对象，不是标准 traceback
                try:
                    tb_str = str(call.excinfo.getrepr())
                    _test_logger.error(f"堆栈跟踪:\n{tb_str}")
                except Exception as e:
                    _test_logger.error(f"无法获取堆栈跟踪: {e}")
            
            _test_logger.error(f"{'='*60}")
        elif rep.outcome == "skipped":
            _test_logger.warning(f"测试跳过 | 文件: {test_file} | 类: {test_class} | 用例: {test_name}")
            if rep.longrepr:
                _test_logger.warning(f"跳过原因: {rep.longrepr}")
    
    # 记录测试结束
    if rep.when == "teardown":
        _test_logger.info(f"测试结束 | 文件: {test_file} | 类: {test_class} | 用例: {test_name}")
        _test_logger.info(f"{'='*60}")
    
    return rep