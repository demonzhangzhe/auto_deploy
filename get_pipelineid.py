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


def get_pipelineid(projectname,projectid,pipelinename,token):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{projectid}/api/pipelines/list"
    payload = {"name": f"{pipelinename}","project_ids": [projectid]}
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("post", url, headers=headers, json=payload)
    if data is not None:
        if data.get('total') == 1:
            pipelines = data['pipelines'][0]['pipeline_id']
            print(f"{projectname} 下的 {pipelinename} 流水线ID获取成功: {pipelines}")
            logging.info(f"{projectname} 下的 {pipelinename} 流水线ID获取成功: {pipelines}")
            return pipelines
        elif data.get('total') == 0:
            print(f"{projectname} 下未找到名为 {pipelinename} 的流水线")
            logger.error(f"{projectname} 下未找到名为 {pipelinename} 的流水线")
            sys.exit(1)
            #return f"{projectname} 下未找到名为 {pipelinename} 的流水线"
        else:
            logger.error(f"{projectname} 下存在多个 {pipelinename} 的流水线, {pipelinename} 的流水线每个域只能有一个")
            print(f"{projectname} 下存在多个 {pipelinename} 的流水线, {pipelinename} 的流水线每个域只能有一个")
            sys.exit(1)
            #return f"{projectname} 下存在多个 {pipelinename} 的流水线, {pipelinename} 的流水线每个域只能有一个"

    else:
        return f"{pipelinename} 的流水线ID获取失败"