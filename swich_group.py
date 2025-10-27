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




def swich_group(projectid, groupid, pipelineid, pipelinename,projectname,token):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{projectid}/api/pipeline-group/pipeline/move"
    payload = {
        "group_id": groupid,
        "pipelines": [{
            "pipeline_id": pipelineid,
            "pipeline_name": pipelinename
        }]
    }
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data=safe_request.safe_request("post", url, headers=headers, json=payload)
    if data is not None:
        return data
        #print(f"{projectname} {pipelinename} 流水线已成功移动到分组")
        #logging.info(f"{projectname} {pipelinename} 流水线已成功移动到分组")
    else:
        logger.error(f"{projectname} {pipelinename} 流水线已成功移动到分组")
        print(f"{projectname} {pipelinename} 流水线已成功移动到分组")
        sys.exit(1)
        #return f"{projectname} {pipelinename} 流水线已成功移动到分组"

'''
if __name__ == '__main__':
    projectid = sys.argv[1]
    groupid = sys.argv[2]  # 实例ID列表
    pipelineid = sys.argv[3]
    pipelinename = sys.argv[4]
    projectname = sys.argv[5]
    token = sys.argv[6]  # 认证 Token
    swich_group(projectid, groupid, pipelineid, pipelinename, projectname, token)
'''