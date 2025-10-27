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

def create_setroute(project_id,gateway_id,enterprise_project_id,modelname,ns,random_num,token):



    # 创建的路由名与路由规则名


    url = f"https://cse.ap-southeast-3.myhuaweicloud.com/v2/{project_id}/enginemgr/gateways/{gateway_id}/routes"

    headers = {
        "X-Enterprise-Project-Id": enterprise_project_id,
        "X-Auth-Token": token,
        "Content-Type": "application/json;charset=UTF-8"
    }

    payload = {
        "name": modelname,
        "spec": {
            "hosts": [f"{modelname}.dgfat.com"],  # 绑定的域名
            "http": [
                {
                    "match": [
                        {
                            "headers": {},
                            "ignoreUriCase": False,
                            "method": {
                                "regex": "PATCH|POST|GET|DELETE|PUT|OPTIONS|HEAD"
                            },
                            "queryParams": {},
                            "uri": {
                                "prefix": "/"
                            }
                        }
                    ],
                    "name": f"http-{random_num}-{modelname}",
                    #"name": f"http-{random_num}-{modelname}.dgfat.com",
                    "route": [
                        {
                            "destination": {
                                "host": f"{modelname}.DEFAULT-GROUP.{ns}.nacos"
                            },
                            "headers": {},
                            "weight": 100
                        }
                    ]
                }
            ]
        },
        "status": "enabled"
    }
    data=safe_request.safe_request("post", url, headers=headers, json=payload)
    if data is not None:
        return f"华为云应用网关 {ns} 下的路由 {modelname}.dgfat.com 创建成功"
    else:
        logger.error(f"华为云应用网关 {ns} 下的路由 {modelname}.dgfat.com 创建失败")
        print(f"华为云应用网关 {ns} 下的路由 {modelname}.dgfat.com 创建失败")
        sys.exit(1)
        #return f"华为云应用网关 {ns} 下的路由 {modelname}.dgfat.com 创建失败"
    #logging.info(f"Route record {ns} {modelname}.dgfat.com created successfully")
    #print(f"Route record {ns} {modelname}.dgfat.com created successfully")


'''
if __name__ == '__main__':
    project_id = sys.argv[1]  # 项目ID
    gateway_id = sys.argv[2]  # 网关ID
    enterprise_project_id = sys.argv[3]  # 企业项目ID
    modelname = sys.argv[4]  # 路由名称
    ns = sys.argv[5]  # 模型名称
    random_num = sys.argv[6]  # 随机数
    token = sys.argv[7]  # 认证 Token

    create_setroute(project_id,gateway_id,enterprise_project_id,modelname,ns,random_num,token)
'''