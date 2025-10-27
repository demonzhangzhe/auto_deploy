import requests
import sys
import logging
from main import init_token
import safe_request
from get_projectid import get_projectid
import json,base64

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

# 当彻底下线aws后,删除aws的流水线和deployment.yaml文件,把aliyun为后缀的流水线后缀取消，并把流水线中的deployment-aliyun.yaml替换为deployment.yaml，前提要先删除原先的aws的流水线
def errprint(test):
    print("\033[31m" + f"{test}" + "\033[0m")

def warprint(test):
    print("\033[33m" + f"{test}" + "\033[0m")

def CreatePipelineInfo(project_id, pipelinename,token,groupname,data,definition_b64,pipeline_id):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipelines/{pipeline_id}"
    data["name"] = pipelinename.removesuffix("-aliyun")
    data["definition"] = f"{definition_b64}"
    payload = data

    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("put", url, headers=headers, json=payload)
    if data is not None:
        print (f"流水线组: {groupname} 的 {pipelinename} 流水线修改成功")
    else:
        errprint (f"流水线组:  {groupname} 的 {pipelinename} 流水线修改失败")

def format(definition):
    definition = json.loads(definition)
    for stage in definition["stages"]:
        for job in stage["jobs"]:
            for step in job["steps"]:
                if "inputs" in step:
                    for inp in step["inputs"]:
                        if inp["key"] == "pkg_url" and inp["value"] in ("https://devrepo.devcloud.ap-southeast-3.huaweicloud.com/DevRepoServer/v1/files/download?filename=${PROJECT_ID}/${service_name}/${env}/deployment-aliyun.yaml"):
                            inp["value"] = "https://devrepo.devcloud.ap-southeast-3.huaweicloud.com/DevRepoServer/v1/files/download?filename=${PROJECT_ID}/${service_name}/${env}/deployment.yaml"
                        if inp["key"] == "artifact_yaml_path" and inp["value"] in ("../share/deployment-aliyun.yaml"):
                            inp["value"] = "../share/deployment.yaml"

    definition_str = json.dumps(definition, ensure_ascii=False)
    definition_b64 = base64.b64encode(definition_str.encode("utf-8")).decode("utf-8")
    return definition_b64

def format_greenblue(definition):
    definition = json.loads(definition)
    for stage in definition["stages"]:
        for job in stage["jobs"]:
            for step in job["steps"]:
                if "inputs" in step:
                    for inp in step["inputs"]:
                        if inp["key"] == "pkg_url" and inp["value"] in ("https://devrepo.devcloud.ap-southeast-3.huaweicloud.com/DevRepoServer/v1/files/download?filename=${PROJECT_ID}/${service_name}/${env}/deployment-aliyun.yaml"):
                            inp["value"] = "https://devrepo.devcloud.ap-southeast-3.huaweicloud.com/DevRepoServer/v1/files/download?filename=${PROJECT_ID}/${service_name}/${env}/deployment.yaml"
                        if inp["key"] == "artifact_yaml_path" and inp["value"] in ("../share/deployment-aliyun.yaml"):
                            inp["value"] = "../share/deployment.yaml"
                        if inp["key"] == "pkg_url" and inp["value"] in ("https://devrepo.devcloud.ap-southeast-3.huaweicloud.com/DevRepoServer/v1/files/download?filename=${PROJECT_ID}/${service_name}/${env}/service-aliyun.yaml"):
                            inp["value"] = "https://devrepo.devcloud.ap-southeast-3.huaweicloud.com/DevRepoServer/v1/files/download?filename=${PROJECT_ID}/${service_name}/${env}/service.yaml"
                        if inp["key"] == "artifact_yaml_path" and inp["value"] in ("../share/service-aliyun.yaml"):
                            inp["value"] = "../share/service.yaml"
                        if inp["key"] == "OFFICIAL_SHELL_SCRIPT_INPUT" and inp["value"] in ("namespace=$(grep -E '^\s*namespace:' ../share/deployment-aliyun.yaml | awk '{print $2}')\necho deployment namespace:$namespace\necho ::set-output var=namespace:$namespace"):
                            inp["value"] = "namespace=$(grep -E '^\s*namespace:' ../share/deployment.yaml | awk '{print $2}')\necho deployment namespace:$namespace\necho ::set-output var=namespace:$namespace"

    definition_str = json.dumps(definition, ensure_ascii=False)
    definition_b64 = base64.b64encode(definition_str.encode("utf-8")).decode("utf-8")
    return definition_b64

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

def ShowPipelineDetail(project_id, pipeline_id,token,groupname):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipelines/{pipeline_id}"
    params = {}
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("get", url, headers=headers, params=params)
    if data is not None:
        pipelinename=data["name"]
        definition = data["definition"]
        if groupname == "PROD蓝绿":
            definition_b64 = format_greenblue(definition)
        else:
            definition_b64 = format(definition)
        CreatePipelineInfo(project_id, pipelinename,token,groupname,data,definition_b64,pipeline_id)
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
                        if pipeline_name.strip().endswith(tag) and banned==False:
                            pipeline_id = pipeline.get("pipeline_id")
                            ShowPipelineDetail(project_id, pipeline_id, token, groupname)
                        else:
                            warprint (f"流水线组: {groupname} 的 {pipeline_name} 流水线不符合 {tag} 后缀或已被禁用")
                    else:
                        warprint (f"{pipeline_name} 的流水线的复制品{pipeline_name}{tag}已经存在,无需")
        else:
            errprint (f"流水线ID获取失败")
    else:
        errprint (f"流水线组 {groupname} ID获取失败")

if __name__ == '__main__':
    projectlist = {"MIDDLEWARE"}
    projectlist = {"COMMUNITY"}
    for projectname in projectlist:
        projectid = get_projectid(projectname,init_token())
        #main(projectid,"SERVICE初始化","-aliyun",init_token())
        #main(projectid, "UAT滚动", "-aliyun", init_token())
        #main(projectid, "PROD滚动", "-aliyun", init_token())
        main(projectid, "PROD蓝绿", "-aliyun", init_token())