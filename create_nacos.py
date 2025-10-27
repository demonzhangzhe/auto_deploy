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

def create_nacos(project_id, enterprise_project_id, nacos_id, modelname,tenant,tenant_id,nacos_content,token):
    logger.info(f"project_id={project_id}, enterprise_project_id={enterprise_project_id}, nacos_id={nacos_id}, modelname={modelname},tenant={tenant},tenant_id={tenant_id},nacos_content={nacos_content}")
    url = f"https://cse.ap-southeast-3.myhuaweicloud.com/v1/{project_id}/nacos/v1/cs/configs"

    # 请求头
    headers = {
        "X-Enterprise-Project-Id": enterprise_project_id,
        "X-Auth-Token": token,
        "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
        "x-engine-id": nacos_id,
        "x-namespace-id": tenant_id,
    }



    # 表单请求体
    payload = {
        "dataId": modelname,
        "group": "DEFAULT_GROUP",
        "message": "true",
        "tenant": tenant_id,
        #"content": file_content,
        "content": nacos_content,
        "appName": "",
        "config_tags": "",
        "type": "text",
        "namespaceId": tenant_id
    }

    data=safe_request.safe_request("post", url, headers=headers, data=payload)
    if data is not None:
        return f"{tenant}命名空间下的 {modelname} Nacos 配置成功"
    else:
        logger.error(f"{tenant}命名空间下的 {modelname} Nacos 配置失败")
        print(f"{tenant}命名空间下的 {modelname} Nacos 配置失败")
        sys.exit(1)
        #return f"{tenant}命名空间下的 {modelname} Nacos 配置失败"




'''
if __name__ == '__main__':
    project_id = sys.argv[1]
    enterprise_project_id = sys.argv[2]
    nacos_id = sys.argv[3]
    modelname = sys.argv[4]  # 假设 modelname 作为第四个参数传入
    tenant = sys.argv[5]   # 假设 tenant 是一个固定值或从其他地方获取
    tenant_id = sys.argv[6]  # 假设 txt 作为第五个参数传入
    nacos_content = sys.argv[7]  # 假设 nacos_content 作为第六个参数传入
    token = sys.argv[8]  # 假设 token 作为第五个参数传入
    create_nacos(project_id, enterprise_project_id, nacos_id, modelname,tenant,tenant_id,nacos_content,token)
'''