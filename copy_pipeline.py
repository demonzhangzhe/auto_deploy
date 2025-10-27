import requests
import sys
import logging
from main import init_token
import safe_request
from get_projectid import get_projectid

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

# 将aws的流水线复制一份到aliyun后缀的流水线
def errprint(test):
    print("\033[31m" + f"{test}" + "\033[0m")

def warprint(test):
    print("\033[33m" + f"{test}" + "\033[0m")

def CreatePipelineInfo(project_id, pipelinename,token,groupname,data):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipelines"
    data["name"] = f"{pipelinename}-aliyun"
    payload = data

    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("post", url, headers=headers, json=payload)
    #pipeline_id=data.get("pipeline_id")
    if data is not None:
        print (f"流水线组: {groupname} 的 {pipelinename} 流水线复制成功")
        #bind_variable(project_id,pipeline_id,variable_id,token)
        #swich_group(project_id, group_id, pipeline_id, f"{pipelinename}-aliyun",token)
    else:
        errprint (f"流水线组:  {groupname} 的 {pipelinename} 流水线复制失败")

def swich_group(projectid, groupid, pipelineid, pipelinename,token):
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
        print(f"{pipelinename} 流水线已成功移动到分组")
        #logging.info(f"{projectname} {pipelinename} 流水线已成功移动到分组")
    else:
        errprint(f" {pipelinename} 流水线移动分组失败")
        sys.exit(1)

def get_variable(project_id,pipeline_id,token):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipeline/variable/group/pipeline"
    params = {"pipelineId": pipeline_id}
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("get", url, headers=headers, params=params)
    if data is not None:
        variable_id = []
        for item in data:
                variable_id.append(item.get("id"))
        return variable_id
    else:
        errprint("通用参数组获取失败")

def bind_variable(project_id,pipeline_id,variable_id,token):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipeline/variable/group/relation"
    payload = {
        "pipeline_id": pipeline_id,
        "pipeline_group_ids": variable_id
    }
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data=safe_request.safe_request("post", url, headers=headers, json=payload)
    if data is not None:
        print("通用参数组绑定成功")
    else:
        errprint("通用参数组绑定失败")

def get_groupid(project_id, groupname,token):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipeline-group/tree"
    params = {}
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("get", url, headers=headers, params=params)
    if data is not None:
        for item in data:
            if item.get("name").strip().startswith(groupname):
                gid = item.get("id")
                return gid
        return None
    else:
        return f"流水线组ID获取失败"

def ShowPipelineDetail(project_id, pipeline_id,token,groupname,group_id,variable_id):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipelines/{pipeline_id}"
    params = {}
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("get", url, headers=headers, params=params)
    if data is not None:
        pipelinename=data["name"]
        CreatePipelineInfo(project_id, pipelinename,token,groupname,data)
    else:
        return f"获取流水线信息失败"

def main(project_id,groupname,tag,token):
    group_id = get_groupid(project_id, groupname, token)
    if group_id is not None:
        url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipelines/list"
        payload = {"project_ids": [project_id],"limit":"1000","group_path_id": group_id,"by_group": "true"}
        headers = {
            'Content-Type': 'application/json;charset=utf8',
            'X-Auth-Token': token
        }
        data = safe_request.safe_request("post", url, headers=headers, json=payload)
        if data is not None:
                for pipeline in data.get("pipelines", []):
                    pipeline_name = pipeline.get("name")
                    banned =  pipeline.get("banned")
                    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipelines/list"
                    payload = {"project_ids": [project_id], "limit": "1000", "group_path_id": group_id,
                               "by_group": "true","name": f"{pipeline_name}-aliyun"}
                    headers = {
                        'Content-Type': 'application/json;charset=utf8',
                        'X-Auth-Token': token
                    }
                    data2 = safe_request.safe_request("post", url, headers=headers, json=payload)
                    if not data2["pipelines"]:
                        if not pipeline_name.strip().endswith(tag) and banned==False:
                            pipeline_id = pipeline.get("pipeline_id")
                            variable_id = get_variable(project_id,pipeline_id,token)
                            ShowPipelineDetail(project_id, pipeline_id, token,groupname,group_id,variable_id)
                        else:
                            warprint (f"流水线组: {groupname} 的 {pipeline_name} 流水线不符合 {tag} 后缀或已被禁用")
                    else:
                        warprint (f"{pipeline_name} 的流水线的复制品{pipeline_name}{tag}已经存在,无需重复复制")
        else:
            errprint (f"流水线ID获取失败")
    else:
        errprint (f"流水线组 {groupname} ID获取失败")

if __name__ == '__main__':
    #projectlist = {"BP","AP","GP","PG","AL","AS","SP","SOCIAL","USER","RISK","PAYMENT","GAME","MARKETING","BIGDATA","OPERATION","FOUNDATION","MIDDLEWARE"}
    projectlist = {"BP"}
    for projectname in projectlist:
        projectid = get_projectid(projectname,init_token())
        #main(projectid, "SERVICE初始化", "-aliyun", init_token())
        #main(projectid,"UAT滚动","-aliyun",init_token())
        main(projectid, "PROD滚动", "-aliyun", init_token())
        #main(projectid, "PROD蓝绿", "-aliyun", init_token())
        #batch-pipeline-modifyreplace()