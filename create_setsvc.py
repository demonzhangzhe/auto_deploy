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

def create_setsvc(project_id,gateway_id,enterprise_project_id,ns,modelname,token):


    url = f"https://cse.ap-southeast-3.myhuaweicloud.com/v2/{project_id}/enginemgr/gateways/{gateway_id}/services"

    # 请求头
    headers = {
        "X-Enterprise-Project-Id": enterprise_project_id,
        "X-Auth-Token": token,
        "Content-Type": "application/json;charset=UTF-8"
    }

    payload = {
        "annotations": {
            "groupName": "DEFAULT_GROUP",
            "namespace": ns,
            "namespaceName": ns
        },
        "host": f"{modelname}.DEFAULT_GROUP.{ns}.nacos",
        "name": modelname,
        "service_source_name": f"nacos-{ns}",
        "trafficPolicy": {
            "loadBalancer": {
                "simple": "ROUND_ROBIN"
            }
        }
    }

    data=safe_request.safe_request("post", url, headers=headers, json=payload)
    if data is not None:
        return f"华为云应用网关 {ns} 下的服务 {modelname} 创建成功"
    else:
        logger.error(f"华为云应用网关 {ns} 下的服务 {modelname} 创建失败")
        print(f"华为云应用网关 {ns} 下的服务 {modelname} 创建失败")
        sys.exit(1)
        #return f"华为云应用网关 {ns} 下的服务 {modelname} 创建失败"
    #logging.info(f"Service record {ns} {modelname} created successfully")
    #print(f"Service record  {ns} {modelname}  created successfully")


'''
if __name__ == '__main__':
    project_id = sys.argv[1]
    gateway_id = sys.argv[2]
    enterprise_project_id = sys.argv[3]
    svc_source = sys.argv[4]  # 假设 svc_source 作为第四个参数传入
    ns = sys.argv[5]  # 假设 ns 作为第五个参数传入
    modelname = sys.argv[6]  # 假设 modelname 作为第六个参数传入
    token = sys.argv[7]  # 假设 token 作为第四个参数传入
    create_setsvc(project_id,gateway_id,enterprise_project_id,ns,modelname,token)
'''