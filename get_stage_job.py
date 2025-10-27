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


def get_stage_job(projectname, modelname, projectid, pipelineid, env, token):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{projectid}/api/pipelines/{pipelineid}/pipeline-runs/detail"
    params = {}
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("get", url, headers=headers, params=params)
    if data is not None:
        result = {
            "choose_stages": [],
            "choose_jobs": []
        }
        if env.lower() == "uat" and modelname.lower().startswith("c66-"):
            env_piple = "UAT"
        elif env.lower() == "prod" and modelname.lower().startswith("c66-"):
            env_piple = "PROD"
        elif modelname.lower().startswith("b55-"):
            env_piple = "B55-"

        for stage in data.get("stages", []):
            if stage.get("name", "").startswith(env_piple):
                stage_identifier = stage.get("identifier")
                result["choose_stages"].append(stage_identifier)

                for job in stage.get("jobs", []):
                    if job.get("name") == "环境初始化":
                        job_identifier = job.get("identifier")
                        result["choose_jobs"].append(job_identifier)
                break
        return (result)
    else:
        logger.error(f"获取流水线 {modelname} 的 stage 和 job 失败")
        print(f"获取流水线 {modelname} 的 stage 和 job 失败")
        sys.exit(1)
        #return f"获流水线的stage和job失败"
