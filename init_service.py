import sys
import logging
import requests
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

def init_service(pipelineid,projectname, projectid, modelname, env, stage,job,token):
    url = f"https://devrepo.devcloud.ap-southeast-3.huaweicloud.com/DevRepoServer/v1/files/download?filename={projectid}/{modelname}/{env}/service.yaml"
    params = {}
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    response = requests.get(url, headers=headers, params=params, stream=True, timeout=10)
    if response.status_code == 200:
        # 初始化service服务
        def init_service_1(projectname, projectid, modelname, env, token):

            url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{projectid}/api/pipelines/{pipelineid}/run"
            headers = {
                'Content-Type': 'application/json;charset=utf8',
                'X-Auth-Token': token
            }
            payload = {
                "variables": [{"name": "service_name", "value": modelname}], "choose_jobs": job,
                "choose_stages": stage}
            data = safe_request.safe_request("post", url, headers=headers, json=payload)
            if data is not None:
                print(f"{projectname}下的{modelname}的servie服务初始化成功")
                logger.info(f"{projectname}下的{modelname}的servie服务初始化成功")
            else:
                print(f"{projectname}下的{modelname}的servie服务初始化失败")
                logger.error(f"{projectname}下的{modelname}的servie服务初始化失败")
                sys.exit(1)

        init_service_1(projectname, projectid, modelname, env, token)
    else:
        logger.error("service初始化不能获取到service.yaml文件")
        print("service初始化不能获取到service.yaml文件")
        sys.exit(1)

'''
if __name__ == '__main__':
    projectname = sys.argv[1]
    projectid = sys.argv[2]  # 实例ID列表
    modelname = sys.argv[3]
    env = sys.argv[4]
    token = sys.argv[6]  # 认证 Token
    init_service(projectname, projectid, modelname, env, token)
'''