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

def update_component(Tenant_Pro_Id, modelname, Env_Id, projectname,random,ver,nacos_id,application_id,component_id,Base_Lane_Id,imageurl,token):
    url = f"https://servicestage.ap-southeast-3.myhuaweicloud.com//v3/{Tenant_Pro_Id}/cas/applications/{application_id}/components/{component_id}"
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    payload = {
            "runtime_stack": {
                "name": "Docker",
                "version": "1.0",
                "type": "Docker",
                "deploy_mode": "container"
            },
            "source": {
                "kind": "image",
                "url": f"{imageurl}",
                "storage": "swr",
                "auth": "iam"
            },
           "refer_resources": [
            {
                "id": "dd6e7a43-a7ae-11ef-842d-0255ac100045",
                "type": "cce",
                "parameters": {
                    "name": "app-cce-cluster-fat",
                    "namespace": projectname
                }
            },
            {
                "type": "nacos",
                "id": nacos_id
            }
            ],
            "version": ver,
            "replica": 1,
            "enable_sermant_injection": "true",
            "enable_sermant_spring_register": "false",
            "enable_sermant_dubbo_register": "false",
            "enable_sermant_config": "false",
            "swimlane_id": Base_Lane_Id,
            "config_mode": "ui",
            "workload_kind": "deployment",
            "container_name": modelname,
            "deploy_strategy": {
                "type": "RollingRelease",
                "rolling_release": {
                    "batches": 2
                }
            },
            "update_strategy": {
                "type": "RollingUpdate",
                "max_unavailable": 1,
                "max_surge": "25%",
                "termination_period_seconds": 30,
                "min_ready_seconds": 0,
                "revision_history_limit": 10,
                "progress_deadline_seconds": 600
            },
            "liveness_probe": {
                "type": "http",
                "delay": 60,
                "timeout": 5,
                "scheme": "HTTP",
                "path": "/health",
                "port": 8080,
                "host": ""
            },
            "image_pull_secrets": [
                "default-secret"
            ],
            "name": modelname
        }
    data=safe_request.safe_request("put", url, headers=headers, json=payload)
    if data is not None:
        return f"release-{random} 发布单创建成功"
        #logging.info(f"update component release-{random} created successfully")
        #print(f"update component release-{random} created successfully")
    else:
        logger.error(f"release-{random} 发布单创建失败")
        print(f"release-{random} 发布单创建失败")
        sys.exit(1)

def get_component_info(Tenant_Pro_Id, modelname, Env_Id, projectname, random, ver, nacos_id,Base_Lane_Id, component_id, application_id,token):
    url = f"https://servicestage.ap-southeast-3.myhuaweicloud.com/v3/{Tenant_Pro_Id}/cas/applications/{application_id}/components/{component_id}"
    params = {}

    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("get", url, headers=headers, params=params)
    if data is not None:
        logging.info(f"Component info get successfully")
        print(f"Component info get successfully")
        imageurl = data["source"]["url"]
        update_component(Tenant_Pro_Id, modelname, Env_Id, projectname, random, ver, nacos_id, application_id, component_id,Base_Lane_Id, imageurl, token)
    else:
        logger.error(f"获取组件信息失败")
        print(f"获取组件信息失败")
        sys.exit(1)
        #return f"获取组件信息失败"

'''
if __name__ == '__main__':
    Tenant_Pro_Id = sys.argv[1]
    modelname = sys.argv[2]
    Env_Id = sys.argv[3]
    projectname = sys.argv[4]
    random = sys.argv[5]
    ver = sys.argv[6]
    nacos_id = sys.argv[7]
    application_id = sys.argv[8]
    component_id = sys.argv[9]
    Base_Lane_Id = sys.argv[10]
    token = sys.argv[11]
    get_component_info(Tenant_Pro_Id, modelname, Env_Id, projectname, random, ver, nacos_id,Base_Lane_Id, component_id, application_id,token)
'''