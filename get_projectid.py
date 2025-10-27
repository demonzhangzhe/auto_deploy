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



def get_projectid(projectname,token):
    url = "https://projectman-ext.ap-southeast-3.myhuaweicloud.com/v4/projects"
    params = {"offset": 0, "limit": 100}
    headers = {
        'X-Auth-Token': token,
        "Content-Type": "application/json;charset=UTF-8"
    }
    data = safe_request.safe_request("get", url, headers=headers, params=params)
    if data is not None:
        for project in data.get("projects", []):
            pname = project.get("project_name")
            if isinstance(pname, str) and pname.lower() == projectname.lower():
                pid = project["project_id"]
                #print(f"{pname} 项目ID获取成功: {pid}")
                #logging.info(f"{pname}项目ID获取成功: {pid}")
                return project["project_id"]
        return f"未找到匹配 {projectname} 的项目名称"
    else:
        logger.error(f"未找到匹配 {projectname} 的项目名称")
        print(f"未找到匹配 {projectname} 的项目名称")
        sys.exit(1)
        #return f"{projectname} 的项目ID获取失败"


'''
if __name__ == '__main__':
    projectname = sys.argv[1]
    token = sys.argv[2]  # 认证 Token
    get_projectid(projectname,token)
'''