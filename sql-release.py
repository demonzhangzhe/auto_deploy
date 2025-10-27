import sys
import logging
from main import init_token
import safe_request
import requests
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
def UpdatePipelineInfo(project_id,pipeline_id,token,data2):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/1ac92c24275c4c0aad52bafec867678d/api/pipelines/00f75299b6b84c45842f96521c61c9ae"
    params = {}
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("get", url, headers=headers, params=params)
    if data is not None:
        triggers = data["triggers"]
        variables = data["variables"]

    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipelines/{pipeline_id}"
    git_url = data2["sources"][0]["params"]["git_url"]
    data2["triggers"] = triggers
    data2["triggers"][0]["git_url"] = git_url
    data2["variables"] = variables

    payload = data2
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("put", url, headers=headers, json=payload)
    if data is not None:
        print (f"流水线修改成功")
    else:
        print (f"流水线修改失败")

def ShowPipelineDetail(project_id, pipeline_id,token):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipelines/{pipeline_id}"
    params = {}
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("get", url, headers=headers, params=params)
    if data is not None:
        print("获取流水线信息成功")
        UpdatePipelineInfo(project_id,pipeline_id,token,data)
    else:
        return f"获取流水线信息失败"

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
        return data
        #print(f"{projectname} {pipelinename} 流水线已成功移动到分组")
        #logging.info(f"{projectname} {pipelinename} 流水线已成功移动到分组")
    else:
        logger.error(f"{pipelinename} 流水线已成功移动到分组")
        print(f"{pipelinename} 流水线已成功移动到分组")

def get_groupid(projectid,env,token):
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
            if isinstance(groupname, str) and groupname.lower().startswith(env):
                gid = group["id"]
                return gid

def create_pipeline(project_id,pipelinename,sources,token):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{projectid}/api/pipeline-templates/4a18b27cc2654dd0891e5b82f90db6d0/create-pipeline"
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    payload = {"name": pipelinename, "is_publish": "false", "sources": sources}

    data = safe_request.safe_request("post", url, headers=headers, json=payload)
    if data is not None:
        print("ok")
        pipelineid = data.get("pipeline_id")
        #pipelinename = data.get("name")
        groupid = get_groupid(projectid,"sql",token)
        swich_group(projectid, groupid, pipelineid, pipelinename,token)
        ShowPipelineDetail(project_id, pipelineid,token)
    else:
        print("fail")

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
                return project["project_id"]
        return f"未找到匹配 {projectname} 的项目名称"
    else:
        logger.error(f"未找到匹配 {projectname} 的项目名称")
        print(f"未找到匹配 {projectname} 的项目名称")
        sys.exit(1)



def main(project_id,token):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipelines/list"
    groupid = get_groupid(projectid,"fat发布",token)
    headers = {
        'X-Auth-Token': token,
        "Content-Type": "application/json;charset=UTF-8"
    }
    payload = {"project_ids":[f"{project_id}"],"limit":"1000","group_path_id":groupid,"by_group":"true"}
    data=safe_request.safe_request("post", url, headers=headers, json=payload)
    if data is not None:
        for pipeline in data.get("pipelines", []):
            name = pipeline.get("name", "")
            pipeline_id = pipeline.get("pipeline_id")
            banned = pipeline.get("banned")
            if not "frontend" in name.strip() and banned==False and not name.strip().endswith("-test") and not name.strip().endswith("-aliyun"):
                url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipelines/{pipeline_id}"
                params = {}
                headers = {
                    'Content-Type': 'application/json;charset=utf8',
                    'X-Auth-Token': token
                }
                data = safe_request.safe_request("get", url, headers=headers, params=params)
                sources = data["sources"]
                if data is not None:
                                create_pipeline(project_id,f"sql-release-{name}",sources,token)
                                #break  # 一个前缀匹配就够了


    else:
        logger.error(f"pipeline pipelineid  get filed")
        print(f"pipeline pipelineid get filed")
        sys.exit(1)




if __name__ == '__main__':
    projectlist = {"UPG","DASHFLIX","COMMUNITY","AL","AS","CG","FG","Social","LDD","RISK","PAYMENT","BX","GAME","MIDDLEWARE","FOUNDATION","MARKETING","BIGDATA","SP","GM","TP","OPERATION","USER","GP","PG","AP","BP","DATA"}
    projectlist = {"USER"}
    for projectname in projectlist:
        projectid = get_projectid(projectname, init_token())
        projectid = main(projectid,init_token())
