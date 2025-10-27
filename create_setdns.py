import sys
import logging
import safe_request

# 日志配置
logger = logging.getLogger("default")
console_handler = logging.StreamHandler()
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

logging.basicConfig(
    filename='mylog.log',
    level=logging.INFO,
    encoding='utf-8',
    format="%(asctime)s [%(levelname)s] %(message)s"
)
# 后端服务应用网关创建域名管理
def create_setdns(project_id, gateway_id, enterprise_project_id, modelname,token):

    url = f"https://cse.ap-southeast-3.myhuaweicloud.com/v2/{project_id}/enginemgr/gateways/{gateway_id}/domains"

    # 请求头
    headers = {
        "X-Enterprise-Project-Id": enterprise_project_id,
        "X-Auth-Token": token,
        "Content-Type": "application/json;charset=UTF-8"
    }

    # 请求体
    payload = {
        "host": f"{modelname}.dgfat.com",  # 修改为你要绑定的域名
        "mode": "STANDARD",
        "certificate": "fat-https",
        "ports": [
            {
                "number": 80,
                "protocol": "HTTP"
            },
            {
                "number": 443,
                "protocol": "HTTPS"
            }
        ]
    }
    data=safe_request.safe_request("post", url, headers=headers, json=payload)
    if data is not None:
        return f"{modelname}.dgfat.com 模块创建CSE微服务中心的应用网关的域名配置成功"
    else:
        logger.error(f"{modelname}.dgfat.com 模块创建CSE微服务中心的应用网关的域名配置失败")
        print(f"{modelname}.dgfat.com 模块创建CSE微服务中心的应用网关的域名配置失败")
        sys.exit(1)
        #return f"{modelname}.dgfat.com 模块创建CSE微服务中心的应用网关的域名配置失败"


'''
if __name__ == '__main__':
    project_id = sys.argv[1]
    gateway_id = sys.argv[2]
    enterprise_project_id = sys.argv[3]
    modelname = sys.argv[4]
    token = sys.argv[5]  # 假设 token 作为第四个参数传入

    create_setdns(project_id, gateway_id, enterprise_project_id, modelname,token)
'''