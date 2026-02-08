import requests
import json
from typing import Dict
from logs import get_logger

# 获取HTTP请求日志器
_request_logger = get_logger(name="http_request", log_level="DEBUG")


class BaseRequest:
    """
    强化版 HTTP 请求类
    自动记录详细的请求和响应日志
    """

    def __init__(self, debug=True):
        self.session = requests.Session()
        self.debug = debug  # 控制是否打印日志

    def send_request(self, **kwargs):
        """
        发送 HTTP 请求并自动记录日志

        Args:
            **kwargs: 请求参数，包括:
                method: 请求方法 (GET, POST, PUT, DELETE等)
                url: 请求URL
                headers: 请求头
                params: 查询参数
                data: 表单数据
                json: JSON数据
                files: 文件数据
                case_name: 测试用例名称 (用于日志)
                timeout: 超时时间

        Returns:
            Response: 响应对象
        """
        # 提取日志相关参数
        case_name = kwargs.pop('case_name', '未知用例')
        log_level = kwargs.pop('log_level', 'full')  # full/simple/none

        # 发送请求前记录日志
        if self.debug and log_level != 'none':
            self._log_request(kwargs, case_name, log_level)

        #发送请求
        try:
            response = self.session.request(**kwargs)

            # 请求后记录日志
            if self.debug and log_level != 'none':
                self._log_response(response, case_name, log_level)

            return response

        except Exception as e:
            # 记录请求异常
            if self.debug:
                self._log_exception(e, kwargs, case_name)
            raise

    def _log_request(self, request_kwargs: Dict, case_name: str, log_level: str):
        """记录请求日志"""
        method = request_kwargs.get('method', 'GET').upper()
        url = request_kwargs.get('url', '未知URL')

        _request_logger.info(f"\n{'🚀' * 20} 请求开始 {'🚀' * 20}")
        _request_logger.info(f"📋 用例: {case_name}")
        _request_logger.info(f"📍 方法: {method}")
        _request_logger.info(f"📍 URL: {url}")

        if log_level == 'full':
            # 完整日志模式
            headers = request_kwargs.get('headers')
            if headers:
                safe_headers = self._safe_headers(headers)
                _request_logger.info(f"📍 请求头: {json.dumps(safe_headers, indent=2, ensure_ascii=False)}")

            params = request_kwargs.get('params')
            if params:
                _request_logger.info(f"📍 查询参数: {json.dumps(params, indent=2, ensure_ascii=False)}")

            data = request_kwargs.get('data')
            if data:
                _request_logger.info(f"📍 表单数据: {data}")

            json_data = request_kwargs.get('json')
            if json_data:
                _request_logger.info(f"📍 JSON数据: {json.dumps(json_data, indent=2, ensure_ascii=False)}")

            files = request_kwargs.get('files')
            if files:
                _request_logger.info(f"📍 文件: {list(files.keys())}")
        else:
            # 简化日志模式
            params = request_kwargs.get('params')
            json_data = request_kwargs.get('json')
            data = request_kwargs.get('data')

            if params:
                _request_logger.info(f"📍 参数: {params}")
            elif json_data:
                _request_logger.info(f"📍 数据: {json_data}")
            elif data:
                _request_logger.info(f"📍 数据: {data}")

    def _log_response(self, response: requests.Response, case_name: str, log_level: str):
        """记录响应日志"""
        status_code = response.status_code
        elapsed_time = response.elapsed.total_seconds()
        
        _request_logger.info(f"\n{'✅' * 20} 响应开始 {'✅' * 20}")
        _request_logger.info(f"📋 用例: {case_name}")
        _request_logger.info(f"📊 状态码: {status_code}")
        _request_logger.info(f"📊 请求耗时: {elapsed_time:.3f}秒")

        try:
            response_json = response.json()

            if log_level == 'full':
                # 完整日志模式
                _request_logger.info(f"📊 响应数据:\n{json.dumps(response_json, indent=2, ensure_ascii=False)}")
            else:
                # 简化日志模式
                code = response_json.get('code', '无code字段')
                msg = response_json.get('msg', '无msg字段')
                _request_logger.info(f"📊 业务码: {code}")
                _request_logger.info(f"📊 消息: {msg}")

            # 自动提取常见业务字段
            code = response_json.get('code')
            msg = response_json.get('msg')

            if code is not None:
                status_icon = "🟢" if code == 0 else "🔴"
                _request_logger.info(f"{status_icon} 业务状态: code={code}, msg={msg}")

        except (ValueError, json.JSONDecodeError):
            # 响应不是JSON格式
            text_preview = response.text[:500] + ('...' if len(response.text) > 500 else '')
            _request_logger.warning(f"📊 响应文本: {text_preview}")
        except Exception as e:
            _request_logger.error(f"⚠️ 响应解析异常: {e}", exc_info=True)
        
        _request_logger.info(f"{'✅' * 20} 响应结束 {'✅' * 20}\n")

    def _log_exception(self, exception: Exception, request_kwargs: Dict, case_name: str):
        """记录请求异常日志"""
        method = request_kwargs.get('method', 'GET').upper()
        url = request_kwargs.get('url', '未知URL')
        
        _request_logger.error(f"\n{'❌' * 20} 请求异常 {'❌' * 20}")
        _request_logger.error(f"📋 用例: {case_name}")
        _request_logger.error(f"💥 异常类型: {type(exception).__name__}")
        _request_logger.error(f"💥 异常信息: {str(exception)}")
        _request_logger.error(f"📍 方法: {method}")
        _request_logger.error(f"📍 URL: {url}")
        _request_logger.error(f"{'❌' * 20} 异常结束 {'❌' * 20}\n", exc_info=True)

    def _safe_headers(self, headers: Dict) -> Dict:
        """敏感信息脱敏处理"""
        safe_headers = headers.copy() if headers else {}

        # 处理Authorization头
        if 'Authorization' in safe_headers:
            auth = safe_headers['Authorization']
            if len(auth) > 30:
                safe_headers['Authorization'] = f"{auth[:30]}..."

        # 处理Cookie和其他敏感信息
        sensitive_keys = ['cookie', 'token', 'password', 'secret', 'key']
        for key in list(safe_headers.keys()):
            for sensitive in sensitive_keys:
                if sensitive in key.lower():
                    safe_headers[key] = '***隐藏***'
                    break

        return safe_headers

    def enable_debug(self):
        """启用调试日志"""
        self.debug = True

    def disable_debug(self):
        """禁用调试日志"""
        self.debug = False
