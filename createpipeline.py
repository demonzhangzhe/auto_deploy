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

def createpipeline(pipelinename, projectid, templatesid,env,token):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{projectid}/api/pipeline-templates/{templatesid}/create-pipeline"
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    if env.lower() == "fat":
        payload = {"name":pipelinename,"is_publish":"false","sources":[{"type":"code","params":{"ssh_git_url":f"git@codehub.devcloud.ap-southeast-3.huaweicloud.com/{projectid}/{pipelinename}.git","git_type":"codehub","default_branch":"main","git_url":f"https://codehub.devcloud.ap-southeast-3.huaweicloud.com/{projectid}/{pipelinename}.git","repo_name":pipelinename}}]}
    elif env.lower() == "uat" or env.lower() == "149-gli":
        image_name = pipelinename.split("-", 1)[1]
        payload = {"name":pipelinename,"is_publish":"false","sources":[{"type":"artifact","params":{"artifact_type": "swr","organization": "digi-fat","package_name": f"{image_name}","version": "main","alias": "digi-fat_image"}}]}
    elif env.lower() == "prod" and pipelinename.lower().startswith("c66-"):
        image_name = pipelinename.split("-", 1)[1]
        payload = {"name":pipelinename,"is_publish":"false","sources":[{"type":"artifact","params":{"artifact_type": "swr","organization": "digi-uat","package_name": f"{image_name}","version": "main","alias": "digi-uat_image"}}]}
    elif env.lower() == "prod" and pipelinename.lower().startswith("b55-"):
        image_name = pipelinename.split("-", 1)[1]
        payload = {"name":pipelinename,"is_publish":"false","sources":[{"type":"artifact","params":{"artifact_type": "swr","organization": "digi-fat-arm","package_name": f"{image_name}","version": "main","alias": "digi-fat-arm_image"}}]}
    elif env.lower() == "sql":
        payload = {"name": pipelinename, "is_publish": "false", "sources": [{"type": "code", "params": {
            "ssh_git_url": f"git@codehub.devcloud.ap-southeast-3.huaweicloud.com/{projectid}/backend/{pipelinename}.git",
            "git_type": "codehub", "default_branch": "main",
            "default_branch": "main",
            "git_url": f"https://codehub.devcloud.ap-southeast-3.huaweicloud.com/{projectid}/backend/{pipelinename}.git",
            "repo_name": pipelinename}}]}
        data = safe_request.safe_request("post", url, headers=headers, json=payload)
    if data is not None:
        pipeline_id = data.get("pipeline_id")
        #print(f"{pipelinename} 流水线创建成功，pipeline_id: {pipeline_id}")
        #logging.info(f"{pipelinename} 流水线创建成功，pipeline_id: {pipeline_id}")
        return pipeline_id
    else:
        logger.error(f"创建流水线 {pipelinename} 失败")
        print(f"创建流水线 {pipelinename} 失败")
        sys.exit(1)
        #return f"创建流水线 {pipelinename} 失败"
'''
if __name__ == '__main__':
    pipelinename = sys.argv[1]
    projectid = sys.argv[2]  # 实例ID列表
    templatesid = sys.argv[3]
    env = sys.argv[4]
    token = sys.argv[5]  # 认证 Token
    createpipeline(pipelinename, projectid, templatesid,env,token)
'''