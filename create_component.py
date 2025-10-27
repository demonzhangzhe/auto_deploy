import sys
import time
import logging
import safe_request
import get_component_id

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

def restart_component(project_id, application_id, component_id,ns,modelname, token):
    url = f"https://servicestage.ap-southeast-3.myhuaweicloud.com/v3/{project_id}/cas/applications/{application_id}/components/{component_id}/action"
    payload = {"action": "restart"}
    headers = {
        "X-Auth-Token": token,
        "Content-Type": "application/json;charset=utf8"
    }
    data = safe_request.safe_request("post", url, headers=headers, json=payload)
    if data is not None:
        logging.info(f"{ns} {modelname} component restart successfully")
        print(f"{ns} {modelname} component restart successfully")
        job_id = data.get("job_id")
        while True:
            url = f"https://servicestage.ap-southeast-3.myhuaweicloud.com/v3/{project_id}/cas/jobs/{job_id}"
            params = ""
            data = safe_request.safe_request("get", url, headers=headers, params=params)
            if data["job"]["execution_status"] != "SUCCEEDED":
                print(f"{ns} {modelname} component is still reboot, waiting ...")
                logging.info(f"{ns} {modelname} component is still reboot, waiting ...")
                time.sleep(10)
            else:
                print(f"{ns} {modelname} component has restart completed.")
                logging.info(f"{ns} {modelname} component has restart completed.")
                break  # 等待10秒钟以确保组件重启完成
    else:
        logger.error(f"{ns} {modelname} 组件重启失败")
        print(f"{ns} {modelname} 组件重启失败")
        sys.exit(1)
        #return f"{ns} {modelname} 组件重启失败"

def create_component(project_id,modelname,env_id,ns,ver,nacos,application_id,token):
    url = f"https://servicestage.ap-southeast-3.myhuaweicloud.com/v3/{project_id}/cas/applications/{application_id}/components"

    headers = {
        "X-Auth-Token": token,
        "Content-Type": "application/json;charset=utf8"
    }

    payload = {
        "name": modelname,
        "description": "",
        "labels": [],
        "version": ver,
        "environment_id": env_id,
        "workload_name": modelname,
        "workload_kind": "deployment",
        "runtime_stack": {
            "name": "Docker",
            "version": "1.0",
            "type": "Docker",
            "deploy_mode": "container"
        },
        "refer_resources": [{
            "id": "dd6e7a43-a7ae-11ef-842d-0255ac100045",
            "type": "cce",
            "parameters": {
                "name": "app-cce-cluster-fat",
                "namespace": ns
            }
        },
            {
            "id": nacos,
            "type": "nacos",
            }
        ],
        "create_mode": "import",
        "enable_sermant_injectio": "true",
        "enable_sermant_config": "false",
        "enable_sermant_dubbo_register": "false",
        "enable_sermant_mq_gray": "false",
        "enable_sermant_spring_register": "false"
    }
    data = safe_request.safe_request("post", url, headers=headers, json=payload)
    if data is not None:
        component_id = data['instance_id']
        logging.info(f"{ns} {modelname} components record created successfully")
        print(f"{ns} {modelname} components record created successfully")
        restart_component(project_id, application_id, component_id, ns, modelname, token)
        return component_id
    else:
        logger.error(f"组件导入失败")
        print(f"组件导入失败")
        exit(1)
        #return f"组件导入失败"

if __name__ == '__main__':
    project_id = sys.argv[1]
    modelname = sys.argv[2]
    env_id = sys.argv[3]  # 假设 env_id 作为第三个参数传入
    ns = sys.argv[4]  # 假设 ns 作为第四个参数传入
    ver = sys.argv[5]  # 假设 token 作为第二个参数传入
    nacos = sys.argv[6]  # 假设 nacos 作为第五个参数传入
    application_id = sys.argv[7]  # 假设 application_id 作为第六个参数传入
    token = sys.argv[8]  # 假设 ver 作为第三个参数传入
    create_component(project_id,modelname,env_id,ns,ver,nacos,application_id,token)
