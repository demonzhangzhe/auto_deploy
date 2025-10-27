import requests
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

def run_release_plan(Tenant_Pro_Id, release_plan_id,random, token):
    url = f"https://servicestage.ap-southeast-3.myhuaweicloud.com/v3/{Tenant_Pro_Id}/cas/release-plans/{release_plan_id}/execute"
    payload = {}
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    #safe_request.safe_request("post", url, headers=headers, json=payload)
    #print(f"Release release-{random} plan run successfully.")
    #logging.info(f"Release release-{random} plan run successfully.")
    try:
        response = requests.post(url, headers=headers, json=payload,timeout=10)
        if response.status_code == 204:
            print(f"204 No Content, Release release-{random} plan run successfully.")
            logging.info(f"204 No Content, Release release-{random} plan run successfully.")
            return None
        else:
            response.raise_for_status()
        data = response.json()
        if 'error_code' in data:
            print("An error occurred while calling the release plan run API:", data['error_code'], data.get('error_msg', ''))
            sys.exit(1)
        logging.info(f"Release release-{random} plan run successfully")
        print(f"Release plan release-{random} run successfully")
    except requests.exceptions.HTTPError as e:
        if hasattr(e.response, 'status_code') and e.response.status_code == 204:
            print("忽略 204 错误")
        else:
            print(f"HTTP 错误: {e}")
    except Exception as e:
        print("Request failed：", e)
        try:
            print("Response：", response.text)
        except:
            print(f"Release plan release-{random} run failed.")
            logging.error(f"Release plan release-{random} run failed.")
        return None


def create_release_plan(Tenant_Pro_Id, modelname, Env_Id, projectname, random, ver, nacos_id, tenant_id,Base_Lane_Id,Gray_Lane_Id, component_id, application_id,imageurl,jvm_opts,storages,tolerations,token):
    url = f"https://servicestage.ap-southeast-3.myhuaweicloud.com/v3/{Tenant_Pro_Id}/cas/release-plans"
    if modelname.strip().startswith("c66-"):
        payload = {
            "action": "clone",
            "name": f"release-{random}",
            "desc": "FAT 泳道组中的 fat-gray01 灰度泳道从基线泳道克隆操作",
            "fail_strategy": "stop",
            "swimlane_id": Gray_Lane_Id,
            "components": [
                {
                    "name": f"{modelname}-gray01",
                    "description": "",
                    "runtime_stack": {
                        "url": "",
                        "type": "Docker",
                        "name": "Docker",
                        "deploy_mode": "container",
                        "version": "1.0",
                        "status": "Supported"
                    },
                    "source": {
                        "kind": "image",
                        "url": f"{imageurl}",
                        "storage": "swr",
                        "auth": "iam"
                    },
                    "environment_id": Env_Id,
                    "application_id": application_id,
                    "limit_cpu": 0,
                    "limit_memory": 6,
                    "request_cpu": 0,
                    "request_memory": 2,
                    "replica": 1,
                    "version": ver,
                    "envs": [
                        {
                            "name": "JAVA_TOOL_OPTIONS",
                            "inner": "false",
                            "value": jvm_opts,
                            "from_application": "false",
                            "from_environment": "false"
                        },
                        {
                            "name": "CLOUDDEPLOY_SYS_INCREMENT",
                            "inner": "false",
                            "value": "1732783838434",
                            "from_application": "false",
                            "from_environment": "false"
                        },
                        {
                            "name": "NACOS_NAMESPACE",
                            "inner": "false",
                            "value": tenant_id,
                            "from_application": "false",
                            "from_environment": "false"
                        },
                        {
                            "name": "SERVICE_META_PROJECT",
                            "inner": "false",
                            "value": tenant_id,
                            "from_application": "false",
                            "from_environment": "false"
                        }
                    ],
                    "storages": storages,
                    "update_strategy": {
                        "type": "RollingUpdate",
                        "max_unavailable": 1,
                        "max_surge": "25%",
                        "termination_period_seconds": 30,
                        "min_ready_seconds": 0,
                        "revision_history_limit": 10,
                        "progress_deadline_seconds": 600
                    },
                    "jvm_opts": jvm_opts,
                    "liveness_probe": {
                        "type": "http",
                        "delay": 60,
                        "timeout": 5,
                        "scheme": "HTTP",
                        "port": 8080,
                        "path": "/health",
                        "period_seconds": 10,
                        "success_threshold": 1,
                        "failure_threshold": 3,
                        "parameters": {
                            "port": 8080,
                            "scheme": "HTTP",
                            "path": "/health"
                        }
                    },
                    "readiness_probe": {
                        "delay": 0,
                        "timeout": 0,
                        "path": "/",
                        "period_seconds": 0,
                        "success_threshold": 0,
                        "failure_threshold": 0,
                        "parameters": {
                            "path": "/"
                        }
                    },
                    "startup_probe": {
                        "delay": 0,
                        "timeout": 0,
                        "path": "/",
                        "period_seconds": 0,
                        "success_threshold": 0,
                        "failure_threshold": 0,
                        "parameters": {
                            "path": "/"
                        }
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
                    "platform_type": "cce",
                    "workload_kind": "deployment",
                    "config_mode": "ui",
                    "enable_sermant_injection": "true",
                    "enable_sermant_mq_gray": "false",
                    "enable_sermant_spring_register": "false",
                    "enable_sermant_dubbo_register": "false",
                    "enable_sermant_config": "false",
                    "swimlane_id": Gray_Lane_Id,
                    "swimlane_tag": "fat-gray01",
                    "instance_id": component_id,
                    "container_name": modelname,
                    "image_pull_secrets": [
                        "default-secret"
                    ],
                    "auto_lts_config": {
                        "enable": "false"
                    },
                    "base_lane_instance_id": "",
                    # "seqId": "1752745797561-0.833455",
                    "isMultiContainer": "false",
                    "isCustomK8s": "false",
                    "seq": 1
                }
            ]
        }
    elif modelname.strip().startswith("b55-"):
        payload = {
            "action": "clone",
            "name": f"release-{random}",
            "desc": "FAT 泳道组中的 fat-gray01 灰度泳道从基线泳道克隆操作",
            "fail_strategy": "stop",
            "swimlane_id": Gray_Lane_Id,
            "components": [
                {
                    "name": f"{modelname}-gray01",
                    "description": "",
                    "runtime_stack": {
                        "url": "",
                        "type": "Docker",
                        "name": "Docker",
                        "deploy_mode": "container",
                        "version": "1.0",
                        "status": "Supported"
                    },
                    "source": {
                        "kind": "image",
                        "url": f"{imageurl}",
                        "storage": "swr",
                        "auth": "iam"
                    },
                    "environment_id": Env_Id,
                    "application_id": application_id,
                    "limit_cpu": 0,
                    "limit_memory": 6,
                    "request_cpu": 0,
                    "request_memory": 2,
                    "replica": 1,
                    "version": ver,
                    "envs": [
                        {
                            "name": "JAVA_TOOL_OPTIONS",
                            "inner": "false",
                            "value": jvm_opts,
                            "from_application": "false",
                            "from_environment": "false"
                        },
                        {
                            "name": "CLOUDDEPLOY_SYS_INCREMENT",
                            "inner": "false",
                            "value": "1732783838434",
                            "from_application": "false",
                            "from_environment": "false"
                        },
                        {
                            "name": "NACOS_NAMESPACE",
                            "inner": "false",
                            "value": tenant_id,
                            "from_application": "false",
                            "from_environment": "false"
                        },
                        {
                            "name": "SERVICE_META_PROJECT",
                            "inner": "false",
                            "value": tenant_id,
                            "from_application": "false",
                            "from_environment": "false"
                        }
                    ],
                    "storages": storages,
                    "update_strategy": {
                        "type": "RollingUpdate",
                        "max_unavailable": 1,
                        "max_surge": "25%",
                        "termination_period_seconds": 30,
                        "min_ready_seconds": 0,
                        "revision_history_limit": 10,
                        "progress_deadline_seconds": 600
                    },
                    "jvm_opts": jvm_opts,
                    "tolerations": tolerations,
                    "liveness_probe": {
                        "type": "http",
                        "delay": 60,
                        "timeout": 5,
                        "scheme": "HTTP",
                        "port": 8080,
                        "path": "/health",
                        "period_seconds": 10,
                        "success_threshold": 1,
                        "failure_threshold": 3,
                        "parameters": {
                            "port": 8080,
                            "scheme": "HTTP",
                            "path": "/health"
                        }
                    },
                    "readiness_probe": {
                        "delay": 0,
                        "timeout": 0,
                        "path": "/",
                        "period_seconds": 0,
                        "success_threshold": 0,
                        "failure_threshold": 0,
                        "parameters": {
                            "path": "/"
                        }
                    },
                    "startup_probe": {
                        "delay": 0,
                        "timeout": 0,
                        "path": "/",
                        "period_seconds": 0,
                        "success_threshold": 0,
                        "failure_threshold": 0,
                        "parameters": {
                            "path": "/"
                        }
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
                    "platform_type": "cce",
                    "workload_kind": "deployment",
                    "config_mode": "ui",
                    "enable_sermant_injection": "true",
                    "enable_sermant_mq_gray": "false",
                    "enable_sermant_spring_register": "false",
                    "enable_sermant_dubbo_register": "false",
                    "enable_sermant_config": "false",
                    "swimlane_id": Gray_Lane_Id,
                    "swimlane_tag": "fat-gray01",
                    "instance_id": component_id,
                    "container_name": modelname,
                    "image_pull_secrets": [
                        "default-secret"
                    ],
                    "auto_lts_config": {
                        "enable": "false"
                    },
                    "base_lane_instance_id": "",
                    # "seqId": "1752745797561-0.833455",
                    "isMultiContainer": "false",
                    "isCustomK8s": "false",
                    "seq": 1
                }
            ]
        }

    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("post", url, headers=headers, json=payload)
    if data is not None:
        logging.info(f"Release plan release-{random} created successfully")
        print(f"Release plan release-{random} created successfully")
        release_plan_id = data['release_plan_id']
        run_release_plan(Tenant_Pro_Id, release_plan_id, random, token)
    else:
        logger.error(f"创建发布单 release-{random} 失败")
        print(f"创建发布单 release-{random} 失败")
        sys.exit(1)
        #return f"创建发布单失败"

def get_component_info(Tenant_Pro_Id, modelname, Env_Id, projectname, random, ver, nacos_id, tenant_id,Base_Lane_Id,Gray_Lane_Id, component_id, application_id,token):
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
        jvm_opts = data["jvm_opts"]
        storages = data["storages"]
        if modelname.strip().startswith("c66-"):
            tolerations = ""
        elif modelname.strip().startswith("b55-"):
            tolerations = data["tolerations"]
        create_release_plan(Tenant_Pro_Id, modelname, Env_Id, projectname, random, ver, nacos_id, tenant_id,Base_Lane_Id,Gray_Lane_Id, component_id, application_id, imageurl, jvm_opts,storages,tolerations,token)
    else:
        logger.error(f"获取组件实例信息失败")
        print(f"获取组件实例信息失败")
        sys.exit(1)
        #return f"获取组件实例信息失败"


'''
if __name__ == '__main__':
    Tenant_Pro_Id = sys.argv[1]
    modelname = sys.argv[2]
    Env_Id = sys.argv[3]
    projectname = sys.argv[4]
    random = sys.argv[5]
    ver = sys.argv[6]
    nacos_id = sys.argv[7]
    Base_Lane_Id = sys.argv[8]
    Gray_Lane_Id = sys.argv[9]
    component_id = sys.argv[10]
    application_id = sys.argv[11]
    token = sys.argv[12]
    get_component_info(Tenant_Pro_Id, modelname, Env_Id, projectname, random, ver, nacos_id,Base_Lane_Id, Gray_Lane_Id, component_id, application_id,token)
'''
