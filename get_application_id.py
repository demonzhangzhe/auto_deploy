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

def get_application_id(projectname,Tenant_Pro_Id, token):
    url = f"https://servicestage.ap-southeast-3.myhuaweicloud.com/v3/{Tenant_Pro_Id}/cas/applications"
    params = {}
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("get", url, headers=headers, params=params)
    if data is not None:
        for application in data.get("applications", []):
            aname = application.get("name")
            if isinstance(aname, str) and aname.lower() == projectname.lower():
                aid=application["id"]
                print(f"{aname} 应用ID获取成功: {aid}")
                logging.info(f"{aname} 应用ID获取成功: {aid}")
                return application["id"]
        return f"未找到匹配 {projectname} 的应用名称"
        #sys.exit(1)
    else:
        logger.error(f"{projectname} 的应用ID获取失败")
        print(f"{projectname} 的应用ID获取失败")
        sys.exit(1)
        #return f"{projectname} 的应用ID获取失败"


'''
if __name__ == '__main__':
    projectname = sys.argv[1]
    Tenant_Pro_Id = sys.argv[2]
    token = sys.argv[3]
    get_application_id(projectname, Tenant_Pro_Id, token)
'''