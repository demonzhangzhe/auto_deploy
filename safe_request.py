from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import requests
import json
import logging
import sys
logger = logging.getLogger("default")
# 统一请求超时和重试配置
def get_retry_session(retries=3, backoff_factor=0.3, status_forcelist=(500, 502, 503, 504)):
    session = requests.Session()
    retry = Retry(
        total=retries,
        connect=retries,
        read=retries,
        status=retries,
        backoff_factor=backoff_factor,
        status_forcelist=status_forcelist,
        allowed_methods=["HEAD", "GET", "POST", "PUT", "DELETE"]
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session

# 统一异常捕获
def safe_request(method, url, **kwargs):
    session = get_retry_session()
    try:
        response = session.request(method, url, timeout=10, **kwargs)
        response.raise_for_status()

        try:
            data = response.json()
            if isinstance(data, dict) and 'error_code' in data:
                print("API 返回错误：", data['error_code'], data.get('error_msg', ''))
                logger.error("API 返回错误：", data['error_code'], data.get('error_msg', ''))
                return None
            return data
        except json.JSONDecodeError:
            #logging.warning("非 JSON 响应: %s", response.text)
            print("非 JSON 响应: %s", response.text)
            logger.error("非 JSON 响应: %s", response.text)
            return None

    except requests.RequestException as e:
        #logging.error("请求失败: %s", str(e))
        logger.error("请求失败: %s", str(e))
        print("请求失败: %s", str(e))
        if hasattr(e, 'response') and e.response is not None:
            logging.error("响应内容: %s", e.response.text)
            raise Exception(e.response.text)
        return None

