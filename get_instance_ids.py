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


def get_instance_ids(application_id,modelname, Tenant_Pro_Id,token):
    url = f"https://servicestage.ap-southeast-3.myhuaweicloud.com/v3/{Tenant_Pro_Id}/cas/applications/{application_id}/components"
    params = {}
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("get", url, headers=headers, json=params)
    if data is not None:
        instance_ids = None
        for component in data["components"]:
            if component.get("name") == modelname:
                instance_ids = component.get("id")
                logging.info(f"{modelname} instance_ids get successfully")
                print(f"{modelname} instance_ids get successfully")
                return instance_ids
        return f"未找到匹配 {modelname} 的组件实例名称"
        #logging.info(f"{modelname} instance_ids get failed")
        #print(f"{modelname} instance_ids get failed")
    else:
        logger.error(f"获取组件实例 {modelname} id失败")
        print(f"获取组件实例 {modelname} id失败")
        sys.exit(1)
        #return f"获取组件实例 {modelname} id失败"



'''
if __name__ == '__main__':
    application_id = sys.argv[1]
    instance_name = sys.argv[2]  # 实例ID列表
    token = sys.argv[3]  # 认证 Token
    get_instance_ids(application_id,instance_name,token)
'''
