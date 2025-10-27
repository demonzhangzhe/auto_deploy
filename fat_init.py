import sys
import logging
import time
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

def fat_init(project_id, pipeline_id, cce_namespace,service_name,modeltype,product_name,token):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipelines/{pipeline_id}/run"

    headers = {
        "X-Auth-Token": token,
        "Content-Type": "application/json;charset=UTF-8"
    }
    if cce_namespace.lower() == "marketing":
        service_type = "mkt"
    elif cce_namespace.lower() == "bigdata":
        service_type = "bigdata"
    elif cce_namespace.lower() == "payment":
        service_type = "payment"
    else:
        service_type = "common"

    if modeltype.lower() == "frontend":
        payload = {"variables":[{"name":"cce_namespace","value":cce_namespace},{"name":"service_name","value":service_name}]}
    elif modeltype.lower() == "backend":
        payload = {"variables":[{"name":"cce_namespace","value":cce_namespace},{"name":"service_name","value":service_name},{"name":"product_name","value":product_name},{"name":"service_type","value":service_type}]}

    data=safe_request.safe_request("post", url, headers=headers, json=payload)
    if data is not None:
        logger.info(f"FAT环境初始化流水线{cce_namespace} {service_name} 触发成功")
    else:
        logger.error(f"FAT环境初始化流水线{cce_namespace} {service_name} 触发失败")
        print(f"FAT环境初始化流水线{cce_namespace} {service_name} 触发失败")
        sys.exit(1)
    while True:
        url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipelines/{pipeline_id}/pipeline-runs/detail"
        params = {}
        data = safe_request.safe_request("get", url, headers=headers, params=payload)
        name = data["name"]
        if data["status"] == "RUNNING" or data["status"] == "INIT":
            logger.info("流水线还在运行中,请稍等 ...")
            #print("流水线还在运行中,请稍等 ...")
            time.sleep(30)
        elif data["status"] == "COMPLETED":
            return f"FAT环境初始化 DIGI-BASE 域下的 {name} 流水线执行完成"
            break
        else:
            tmp = data["status"]
            return f"FAT环境初始化 DIGI-BASE 域下的 {name}  流水线执行失败，原因：{tmp}"
            #print(f"Pipeline {cce_namespace} {service_name} has completed.")
            #logging.info(f"Pipeline {cce_namespace} {service_name} has completed.")
            break

'''
if __name__ == '__main__':
    project_id = sys.argv[1]  # 项目ID
    pipeline_id = sys.argv[2]  # 流水线ID
    cce_namespace = sys.argv[3]  # CCE命名空间
    service_name = sys.argv[4]  # 服务名称
    modeltype = sys.argv[5]  # 模型类型
    product_name = sys.argv[6]  # 产品名称
    token = sys.argv[7]  # 认证令牌
    fat_init(project_id, pipeline_id, cce_namespace, service_name, modeltype,product_name,token)
'''