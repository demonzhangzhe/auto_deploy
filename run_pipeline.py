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

def run_pipeline(projectid, pipelineid,modelname,version,alias,pipelinename,token):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{projectid}/api/pipelines/{pipelineid}/run"
    #url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/16b6dd4748454d02a9ac09452d273ea9/api/pipelines/5b729333c5a84823adccaa6ff5d82c3a/run"
    if alias == "digi-fat" or alias == "digi-uat":
        payload = {"sources":[
      {
        "type": "artifact",
        "params": {
          "alias": f"{alias}_image",
          "artifact_params": {
            "version": f"{version}",
            "path": f"swr.ap-southeast-3.myhuaweicloud.com/{alias}/{modelname}:{version}",
            "package_name": f"{modelname}"
          }
        }
      }
    ]}
    elif alias == "fat":
        payload = {"sources": [
            {
                "type": "code",
                "params": {
                    "git_type": "codehub",
                    "default_branch": "master",
                    "git_url": f"https://codehub.devcloud.ap-southeast-3.huaweicloud.com/{projectid}/{modelname}.git",
                    "build_params": {
                        "build_type": "branch",
                        "event_type": "Manual",
                        "target_branch": f"{version}"
                    }
                }
            }
        ]}
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data=safe_request.safe_request("post", url, headers=headers, json=payload)
    if data is not None:
        return data
        #print(f"成功触发执行 {pipelinename} 流水线")
        #logging.info(f"成功触发执行 {pipelinename} 流水线")
    else:
        logger.error(f"流水线 {pipelinename} 运行失败")
        print(f"流水线 {pipelinename} 运行失败")
        sys.exit(1)
        #return f"流水线 {pipelinename} 运行失败"