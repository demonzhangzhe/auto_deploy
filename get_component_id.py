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

def get_component_id(modelname,Tenant_Pro_Id,application_id, token):
    url = f"https://servicestage.ap-southeast-3.myhuaweicloud.com/v2/{Tenant_Pro_Id}/cas/applications/{application_id}/components/overviews"
    params = {}
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("get", url, headers=headers, params=params)
    if data is not None:
        for component in data["components"]:
            for instance in component.get("instances", []):
                if instance.get("instance_name").lower() == modelname.lower():
                    cid = instance["instance_id"]
                    return cid
        return f"未找到匹配 {modelname} 的组件名称"
    else:
        logger.error(f"{modelname} 组件ID获取失败")
        print(f"{modelname} 组件ID获取失败")
        sys.exit(1)
        #return f"{modelname} 组件ID获取失败"

'''
if __name__ == '__main__':
    modelname = sys.argv[1]
    Tenant_Pro_Id = sys.argv[2]
    application_id = sys.argv[3]
    token = sys.argv[4]
    get_component_id(modelname,Tenant_Pro_Id, application_id, token)
'''