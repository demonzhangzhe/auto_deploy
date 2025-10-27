import sys
import logging
import requests
import safe_request
logger = logging.getLogger("default")
logging.basicConfig(
    filename='mylog.log',      # 输出到文件
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)



def init_token(user: str = None,password: str = None)-> str:
    url = "https://iam.ap-southeast-3.myhuaweicloud.com/v3/auth/tokens"
    payload = { "auth": {
                    "identity": {
                    "methods": [
                            "password"
                    ],
                    "password": {
                    "user": {
                        "domain": {
                            "name": "Digi_DevOps"
                        },
                    "name": user,
                    "password": password
                        }
                            }
                                    },
                    "scope": {
                        "project": {
                            "name": "ap-southeast-3"
                        }
                    }
            }}
    '''
    response = safe_request.safe_request("post", url,  json=payload)
    token = response.headers.get('X-Subject-Token')
    return token
    '''
    try:
        response = requests.request("POST", url, json=payload)
        token = response.headers.get('X-Subject-Token')
        return token
    except Exception as e:
        print("请求失败：", e)
        try:
            print("响应内容：", response.text)
        except:
            print("未能获取响应内容")
        return None