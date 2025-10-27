import requests
import sys
import logging
import json,base64
from get_projectid import get_projectid
from main import init_token
import safe_request

def errprint(test):
    print("\033[31m" + f"{test}" + "\033[0m")

def warprint(test):
    print("\033[33m" + f"{test}" + "\033[0m")

# 查看哪些流水线有变量不为空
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
                #print(f"{pname} 项目ID获取成功: {pid}")
                #logging.info(f"{pname}项目ID获取成功: {pid}")
                return project["project_id"]
        return f"未找到匹配 {projectname} 的项目名称"
    else:
        logger.error(f"未找到匹配 {projectname} 的项目名称")
        print(f"未找到匹配 {projectname} 的项目名称")
        sys.exit(1)
        #return f"{projectname} 的项目ID获取失败"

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


def main(projectname,project_id,groupname,token):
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
                    pipeline_id = pipeline.get("pipeline_id")
                    banned =  pipeline.get("banned")
                    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipelines/{pipeline_id}"
                    payload = ""
                    headers = {
                        'Content-Type': 'application/json;charset=utf8',
                        'X-Auth-Token': token
                    }
                    data2 = safe_request.safe_request("get", url, headers=headers, json=payload)
                    if banned==False:
                        pipeline_name = data2.get("name")
                        if data2.get("variables"):
                            print(f"{projectname} 下的 {pipeline_name}的变量不为空")
                    #else:
                     #   warprint (f"流水线组: {groupname} 的 {pipeline_name} 流水线不符合 后缀或已被禁用")
        else:
            errprint (f"流水线ID获取失败")
    else:
        errprint (f"流水线组 {groupname} ID获取失败")






if __name__ == '__main__':
    projectlist = {"BP","AP","GP","PG","AL","AS","SP","SOCIAL","USER","RISK","PAYMENT","GAME","MARKETING","BIGDATA","OPERATION","FOUNDATION"}
    #projectlist = {"SOCIAL"}
    for projectname in projectlist:
        project_id = get_projectid(projectname,init_token())
        main(projectname,project_id,"UAT滚动",init_token())