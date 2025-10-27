import copy
import uuid

import requests
import sys
import logging
import json,base64

from main import init_token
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

# aws和阿里云分成2个task 类似aa
def errprint(test):
    print("\033[31m" + f"{test}" + "\033[0m")

def UpdatePipelineInfo(project_id,pipeline_id, pipelinename,definition_b64,token,groupname,sources,data):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipelines/{pipeline_id}"
    data["definition"] = f"{definition_b64}"
    payload =data

    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("put", url, headers=headers, json=payload)
    if data is not None:
        print (f"流水线组: {groupname} 的 {pipelinename} 流水线修改成功")
    else:
        errprint (f"流水线组:  {groupname} 的 {pipelinename} 流水线修改失败")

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
        errprint(f"未找到匹配 {projectname} 的项目名称")
        sys.exit(1)
        #return f"{projectname} 的项目ID获取失败"

def get_endpoints(endpointsname,project_id,token):
    url="https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v1/serviceconnection/endpoints"
    params = {"project_uuid":project_id,"region_name":"ap-southeast-3"}
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("get", url, headers=headers, params=params)
    if data is not None:
        for ep in data["result"]["endpoints"]:
            if ep["name"] == endpointsname:
                uuid_value = ep["uuid"]
                return uuid_value
                break
    else:
        return f"获取服务扩展点失败"

###############修改推送镜像####################
def find_step_by_name(steps, name):
    for s in steps:
        if s.get("name") == name:
            return s
    return None

def set_inputs(step, kv):
    # 仅修改传入的 step；不会影响模板或 ECR 步骤
    for inp in step.get("inputs", []):
        k = inp.get("key")
        if k in kv:
            inp["value"] = kv[k]

def make_clone(template_step, new_name):
    s = copy.deepcopy(template_step)
    s["name"] = new_name
    # 确保 identifier 唯一，避免后续扫描混淆
    s["identifier"] = f"{template_step.get('identifier', 'step')}-{uuid.uuid4().hex[:8]}-acr"
    # 这些字段一般由系统生成，置空更安全（可选）
    if "id" in s: s["id"] = None
    if "identifier_old" in s: s["identifier_old"] = None
    return s

def format(endpointsname,endpointsuuid,acr_endpointsuuid,image_name,definition):
    if endpointsname == "UAT_SG_ACK":
        ACR_PARAM_UPDATES = {
            "登录ACR仓库": {"OFFICIAL_SHELL_SCRIPT_INPUT": "export ALIYUN_AK=\"${ACR_ACCESS_KEY_ID}\"\nexport ALIYUN_SK=\"${ACR_SECRET_ACCESS_KEY}\"\nexport REGION=\"cn-hangzhou\"   \n\nprintf '%s' \"$ALIYUN_SK\" | docker login --username \"$ALIYUN_AK\" --password-stdin ${acr_url}"},
            #"登录ACR仓库": {"input_option": "docker","endpoint": f"{acr_endpointsuuid}"},
            "生成ACR镜像TAG": {"target_url": f"{image_name}:uat_${{{{ image_tag }}}}"},
            "推送镜像至ACR": {"push_url": f"{image_name}:uat_${{{{ image_tag }}}}"},
            "滚动部署阿里云": {"image_name": f"{image_name}", "kubeconfig_endpoint": f"{endpointsuuid}"},
            "回滚阿里云": {"kubeconfig_endpoint": f"{endpointsuuid}"},
        }
    elif endpointsname == "PROD_SG_ACK":
        ACR_PARAM_UPDATES = {
            "登录ACR仓库": {"OFFICIAL_SHELL_SCRIPT_INPUT": "export ALIYUN_AK=\"${ACR_ACCESS_KEY_ID}\"\nexport ALIYUN_SK=\"${ACR_SECRET_ACCESS_KEY}\"\nexport REGION=\"cn-hangzhou\"   \n\nprintf '%s' \"$ALIYUN_SK\" | docker login --username \"$ALIYUN_AK\" --password-stdin ${acr_url}"},
            #"登录ACR仓库": {"input_option": "docker","endpoint": f"{acr_endpointsuuid}"},
            "生成ACR镜像TAG": {"target_url": f"{image_name}:${{{{ jobs.image_tag.outputs.image_tag }}}}"},
            "推送镜像至ACR": {"push_url": f"{image_name}:${{{{ jobs.image_tag.outputs.image_tag }}}}"},
            "滚动部署阿里云": {"image_name": f"{image_name}", "kubeconfig_endpoint": f"{endpointsuuid}"},
            "回滚阿里云": {"kubeconfig_endpoint": f"{endpointsuuid}"},
        }
    definition = json.loads(definition)

    for stage in definition["stages"]:
        if stage["name"].strip() == "滚动部署":
            jobs = stage["jobs"]

            # 找到 "滚动部署" job
            rolling_job = next(job for job in jobs if job["name"].strip() == "滚动部署")

            # 深拷贝一份作为 "阿里云滚动部署"
            aliyun_job = copy.deepcopy(rolling_job)

            # 修改字段
            aliyun_job["name"] = "滚动部署_阿里云"
            aliyun_job["identifier"] = "rolling_deploy_aliyun"
            aliyun_job["depends_on"] = ["rolling_deploy"]
            #aliyun_job["unfinished_steps"] = ""

            # 修改 steps 里的 image_name 和 kubeconfig_endpoint
            for step in aliyun_job["steps"]:
                for inp in step.get("inputs", []):
                    if inp["key"] == "image_name":
                        inp["value"] = image_name
                    if inp["key"] == "kubeconfig_endpoint":
                        inp["value"] = endpointsuuid

            # 把新 job 插入到 stage jobs 里
            jobs.append(aliyun_job)

            # 修改 "回滚审批通知" 的 depends_on
            for job in jobs:
                if job["name"].strip() == "回滚审批通知":
                    job["depends_on"] = ["aliyun_deploy"]

    NEED_UPDATE = {"回滚审批通知", "异常回滚前确认", "部署失败通知"}
    for stage in definition.get("stages", []):
        if stage.get("name") and stage["name"].strip() == "滚动部署":
            for job in stage.get("jobs", []):
                if job.get("name") and job["name"].strip() in NEED_UPDATE:
                    job["condition"] = "${{ jobs.rolling_deploy.status == 'CANCELED'  || jobs.rolling_deploy.status == 'FAILED' || jobs.aliyun_deploy.status == 'CANCELED'  || jobs.aliyun_deploy.status == 'FAILED' }}"
                    job["condition_tag"] = "[[{\"type\":\"text\",\"textStr\":\" jobs.rolling_deploy.status == 'CANCELED'  || jobs.rolling_deploy.status == 'FAILED' || jobs.aliyun_deploy.status == 'CANCELED'  || jobs.aliyun_deploy.status == 'FAILED' \"}]]"

    for stage in definition.get("stages", []):
        for job in stage.get("jobs", []):
            if job.get("identifier") == "push_image":
               # continue

                steps = job.get("steps", [])
                # 找到“清理本地镜像”
                cleanup_index = next((i for i, st in enumerate(steps) if st.get("name").strip() == "清理本地镜像"), None)
                if cleanup_index is None:
                    continue

                # 找到 ECR 模板三步（仅用作模板，不会修改它们）
                tpl_login_ecr = find_step_by_name(steps, "登录ECR仓库")
                #tpl_login_ecr = find_step_by_name(steps, "登录SWR")
                tpl_tag_ecr = find_step_by_name(steps, "生成ECR镜像TAG")
                tpl_push_ecr = find_step_by_name(steps, "推送镜像至ECR")
                if not (tpl_login_ecr and tpl_tag_ecr and tpl_push_ecr):
                    raise RuntimeError("未找到 ECR 模板步骤，无法克隆生成 ACR 步骤。")

                # 生成 ACR 三步（深拷贝 + 改名 + 新 identifier）
                new_login_acr = make_clone(tpl_login_ecr, "登录ACR仓库")
                new_tag_acr   = make_clone(tpl_tag_ecr, "生成ACR镜像TAG")
                new_push_acr  = make_clone(tpl_push_ecr, "推送镜像至ACR")

                # 仅给新建的 ACR 步骤改入参
                set_inputs(new_login_acr, ACR_PARAM_UPDATES["登录ACR仓库"])
                set_inputs(new_tag_acr,   ACR_PARAM_UPDATES["生成ACR镜像TAG"])
                set_inputs(new_push_acr,  ACR_PARAM_UPDATES["推送镜像至ACR"])

                # 仅调整 sequence：保持 ECR 步骤原样；把 ACR 插在清理前
                seq_start = steps[cleanup_index].get("sequence", cleanup_index)
                new_login_acr["sequence"] = seq_start
                new_tag_acr["sequence"]   = seq_start + 1
                new_push_acr["sequence"]  = seq_start + 2
                steps[cleanup_index]["sequence"] = seq_start + 3  # 仅移动清理步

                # 插入到清理步之前（不会修改任何 ECR 步骤对象）
                steps[cleanup_index:cleanup_index] = [new_login_acr, new_tag_acr, new_push_acr]

            #elif job.get("identifier") == "rolling_deploy":
             #   pass

            elif job.get("identifier") == "auto_rolling" or job.get("identifier") == "JOB_DYRaW":
                steps = job.get("steps", [])
                cleanup_index = next((i for i, st in enumerate(steps) if st.get("name").strip() == "回滚"), None)
                if cleanup_index is None:
                    continue

                tpl_rolling = find_step_by_name(steps, "回滚")
                new_rolling = make_clone(tpl_rolling, "回滚阿里云")
                set_inputs(new_rolling, ACR_PARAM_UPDATES["回滚阿里云"])

                seq_start = steps[cleanup_index].get("sequence", cleanup_index)
                new_rolling["sequence"] = seq_start
                steps[cleanup_index]["sequence"] = seq_start + 1

                steps[cleanup_index:cleanup_index] = [new_rolling]




    definition_str = json.dumps(definition, ensure_ascii=False)
    definition_b64 = base64.b64encode(definition_str.encode("utf-8")).decode("utf-8")
    return definition_b64

def ShowPipelineDetail(project_id, pipeline_id, endpointsname,acr_endpointsname,image_name,token,groupname):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipelines/{pipeline_id}"
    params = {}
    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }
    data = safe_request.safe_request("get", url, headers=headers, params=params)
    if data is not None:
        definition=data["definition"]
        sources=data["sources"]
        pipelinename=data["name"]
        endpointsuuid=get_endpoints(endpointsname,project_id, token)
        acr_endpointsuuid=get_endpoints(acr_endpointsname,project_id, token)
        definition_b64=format(endpointsname,endpointsuuid,acr_endpointsuuid,image_name,definition)
        UpdatePipelineInfo(project_id,pipeline_id, pipelinename,definition_b64,token,groupname,sources,data)
    else:
        return f"获取流水线信息失败"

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
            if item.get("name") == groupname:
                gid = item.get("id")
                return gid
        return None
    else:
        return f"流水线组ID获取失败"

def main(project_id,groupname,tag,endpointsname,acr_endpointsname,image_name,token):
    group_id=get_groupid(project_id, groupname, token)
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
                        if pipeline_name.strip().startswith(tag) and banned==False:
                            pipeline_id = pipeline.get("pipeline_id")
                            ShowPipelineDetail(project_id, pipeline_id, endpointsname,acr_endpointsname, image_name, token,groupname)
                        else:
                            errprint (f"流水线组: {groupname} 的 {pipeline_name} 流水线不符合 {tag} 前缀")
        else:
            errprint (f"{tag} 的流水线ID获取失败")
    else:
        errprint (f"流水线组 {groupname} ID获取失败")


if __name__ == '__main__':
    projectlist = {"MIDDLEWARE"}
    #projectlist = {"COMMUNITY"}
    for projectname in projectlist:
        projectid = get_projectid(projectname,init_token())
        main(projectid,"SERVICE初始化","aa-","UAT_SG_ACK","ALIYUN_SG_ACR","${acr_image_host}/${service_name}",init_token())


