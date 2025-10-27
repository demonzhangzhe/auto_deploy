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


def get_groupid(projectid, env, deploymodel,token):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{projectid}/api/pipeline-group/tree"
    params = {}
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("get", url, headers=headers, params=params)
    if data is not None:
        for group in data:
            groupname = group.get("name", "")
            if isinstance(groupname, str) and groupname.lower().startswith(env.lower())  and env.lower() == "b55-fat":
                gid = group["id"]
                #print(f"{groupname} 的流水线分组ID获取成功:{gid}")
                #logging.info(f"{groupname} 的流水线分组ID获取成功:{gid}")
                return gid
            elif isinstance(groupname, str) and groupname.lower().startswith(env.lower()) and deploymodel.lower() in groupname.lower():
                gid = group["id"]
                #print(f"{groupname} 的流水线分组ID获取成功:{gid}")
                #logging.info(f"{groupname} 的流水线分组ID获取成功:{gid}")
                return gid
            elif isinstance(groupname, str) and groupname.lower().startswith(env.lower()) and env.lower() == "fat":
                gid = group["id"]
                #print(f"{groupname} 的流水线分组ID获取成功: {gid}")
                #logging.info(f"{groupname} 的流水线分组ID获取成功: {gid}")
                return gid
            elif isinstance(groupname, str) and groupname.lower().startswith(env.lower()) and env.lower() == "prod-b55":
                gid = group["id"]
                #print(f"{groupname} 的流水线分组ID获取成功: {gid}")
                #logging.info(f"{groupname} 的流水线分组ID获取成功: {gid}")
                return gid
            elif isinstance(groupname, str) and groupname.lower().startswith(env.lower()) and env.lower() == "149-gli":
                gid = group["id"]
                #print(f"{groupname} 的流水线分组ID获取成功: {gid}")
                #logging.info(f"{groupname} 的流水线分组ID获取成功: {gid}")
                return gid
            elif isinstance(groupname, str) and groupname.lower().startswith(env.lower()) and env.lower() == "sql":
                gid = group["id"]
                #print(f"{groupname} 的流水线分组ID获取成功: {gid}")
                #logging.info(f"{groupname} 的流水线分组ID获取成功: {gid}")
                return gid
        return f"未找到匹配 {deploymodel} 的流水线组"
    else:
        logger.error(f"未找到匹配 {deploymodel} 的流水线组名")
        print(f"未找到匹配 {deploymodel} 的流水线组名")
        sys.exit(1)
        #return f"{deploymodel} 的流水线组ID获取失败"


'''
if __name__ == '__main__':
    projectid = sys.argv[1]
    env = sys.argv[2]  # 实例ID列表
    deploymodel = sys.argv[3]
    token = sys.argv[4]  # 认证 Token
    get_groupid(projectid, env, deploymodel,token)
'''