import requests
import sys
import logging
import json,base64
from get_projectid import get_projectid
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

# 把后缀为-aliyun的流水线直接在原来流水线上修改为阿里云相关配置
def errprint(test):
    print("\033[31m" + f"{test}" + "\033[0m")

def warprint(test):
    print("\033[33m" + f"{test}" + "\033[0m")

def UpdatePipelineInfo(project_id,pipeline_id, pipelinename,definition_b64,token,groupname,sources,data):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipelines/{pipeline_id}"
    data["definition"] = f"{definition_b64}"
    #data["is_publish"] = "true"
    #data["variables"].append({"name": "service_name","value": "${digi-uat_image_ARTIFACT_NAME}-aliyun","type": "string"})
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




def format_greenblue(endpointsuuid,acr_endpointsuuid,image_name,definition):
    definition = json.loads(definition)
    for stage in definition["stages"]:
        for job in stage["jobs"]:
            for step in job["steps"]:
                if step.get("name") == "登录ECR仓库":
                    step["name"] = "登录ACR仓库"
                    step["task"] = "official_docker"
                    step["official_task_version"] = "0.0.3"
                    step["endpoint_ids"] = [acr_endpointsuuid]
                    step["inputs"] = [
                        {"key": "option", "value": "login"},
                        {"key": "input_option", "value": "docker"},
                        {"key": "endpoint", "value": acr_endpointsuuid},
                        #{"key": "pull_url", "value": ""},
                        #{"key": "source_url", "value": ""},
                        #{"key": "target_url", "value": ""},
                        #{"key": "push_url", "value": ""},
                        #{"key": "rmi_url", "value": ""},
                        {"key": "choice", "value": "false"},
                    ]
                if step.get("name") == "生成ECR镜像TAG":
                    step["name"] = "生成ACR镜像TAG"
                if step.get("name") == "推送镜像至ECR":
                    step["name"] = "推送镜像至ACR"
                    # 修改部署和回滚的任务版本为0.7.3
                if step.get("name") == "滚动部署":
                    step["endpoint_ids"] = [endpointsuuid]
                    #step["task"] = "kubernetes_deploy_plugin@0.7.3"
                if step.get("name") == "回滚":
                    step["endpoint_ids"] = [endpointsuuid]
                    #step["task"] = "kubernetes_deploy_plugin@0.7.3"
                    # 修改回滚的延时为原来的2倍
                #if step.get("name") == "服务无异常确认继续":
                #    for step in job.get("steps", []):
                #        for inp in step.get("inputs", []):
                #            if inp.get("key") == "delay_time":
                #                old_value = int(inp["value"])
                #                inp["value"] = old_value * 2
                if "inputs" in step:
                    for inp in step["inputs"]:
                        # 替换 kubeconfig_endpoint
                        if inp["key"] == "kubeconfig_endpoint":
                            inp["value"] = endpointsuuid
                        # 替换 image_name
                        if (inp["key"] == "target_url" or inp["key"] == "push_url") and inp["value"] == "${ecr_image_host}/${service_name}:uat_${image_tag}":
                            inp["value"] = f"{image_name}:uat_${{image_tag}}"
                        if (inp["key"] == "target_url" or inp["key"] == "push_url") and inp["value"] == "${ecr_image_host}/${service_name}:${{ jobs.image_tag.outputs.image_tag }}":
                            inp["value"] = f"{image_name}:${{{{ jobs.image_tag.outputs.image_tag }}}}"
                        if inp["key"] == "OFFICIAL_SHELL_SCRIPT_INPUT" and inp["value"] in ("export AWS_DEFAULT_REGION=ap-southeast-1\nexport AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID}\nexport AWS_SECRET_ACCESS_KEY=${AWS_SECRET_ACCESS_KEY}\naws ecr get-login-password --region ap-southeast-1 | docker login --username AWS --password-stdin ${ecr_url}"):
                            inp["value"] = "echo '${acr_password}'| docker login --username ${acr_name} --password-stdin ${acr_url}"
                        if inp["key"] == "OFFICIAL_SHELL_SCRIPT_INPUT" and inp["value"] in ("namespace=$(grep -E '^\s*namespace:' ../share/deployment.yaml | awk '{print $2}')\necho deployment namespace:$namespace\necho ::set-output var=namespace:$namespace"):
                            inp["value"] = "namespace=$(grep -E '^\s*namespace:' ../share/deployment-aliyun.yaml | awk '{print $2}')\necho deployment namespace:$namespace\necho ::set-output var=namespace:$namespace"
                        if inp["key"] == "pkg_url" and inp["value"] == "https://devrepo.devcloud.ap-southeast-3.huaweicloud.com/DevRepoServer/v1/files/download?filename=${PROJECT_ID}/${service_name}/${env}/deployment.yaml":
                            inp["value"] = "https://devrepo.devcloud.ap-southeast-3.huaweicloud.com/DevRepoServer/v1/files/download?filename=${PROJECT_ID}/${service_name}/${env}/deployment-aliyun.yaml"
                        if inp["key"] == "pkg_url" and inp["value"] == "https://devrepo.devcloud.ap-southeast-3.huaweicloud.com/DevRepoServer/v1/files/download?filename=${PROJECT_ID}/${service_name}/prod/service.yaml":
                            inp["value"] = "https://devrepo.devcloud.ap-southeast-3.huaweicloud.com/DevRepoServer/v1/files/download?filename=${PROJECT_ID}/${service_name}/${env}/service-aliyun.yaml"
                        if inp["key"] == "image_name" and inp["value"] == "${ecr_image_host}/${service_name}":
                            inp["value"] = "${acr_image_host}/${service_name}"
                            #inp["value"] = image_name  #
                        if inp["key"] == "artifact_yaml_path" and inp["value"] == "../share/deployment.yaml":
                            inp["value"] = "../share/deployment-aliyun.yaml"
                        if inp["key"] == "artifact_yaml_path" and inp["value"] == "../share/service.yaml":
                            inp["value"] = "../share/service-aliyun.yaml"

    definition_str = json.dumps(definition, ensure_ascii=False)
    definition_b64 = base64.b64encode(definition_str.encode("utf-8")).decode("utf-8")
    return definition_b64




def format(endpointsuuid,acr_endpointsuuid,image_name,definition):
    definition = json.loads(definition)
    for stage in definition["stages"]:
        for job in stage["jobs"]:
            for step in job["steps"]:
                if step.get("name") == "登录ECR仓库":
                    step["name"] = "登录ACR仓库"
                    step["task"] = "official_docker"
                    step["official_task_version"] = "0.0.3"
                    step["endpoint_ids"] = [acr_endpointsuuid]
                    step["inputs"] = [
                        {"key": "option", "value": "login"},
                        {"key": "input_option", "value": "docker"},
                        {"key": "endpoint", "value": acr_endpointsuuid},
                        #{"key": "pull_url", "value": ""},
                        #{"key": "source_url", "value": ""},
                        #{"key": "target_url", "value": ""},
                        #{"key": "push_url", "value": ""},
                        #{"key": "rmi_url", "value": ""},
                        {"key": "choice", "value": "false"},
                    ]
                if step.get("name") == "生成ECR镜像TAG":
                    step["name"] = "生成ACR镜像TAG"
                if step.get("name") == "推送镜像至ECR":
                    step["name"] = "推送镜像至ACR"
                    # 修改部署和回滚的任务版本为0.7.3
                if step.get("name") == "滚动部署":
                    step["task"] = "kubernetes_deploy_plugin@0.7.3"
                    step["endpoint_ids"] = [endpointsuuid]
                if step.get("name") == "回滚":
                    step["task"] = "kubernetes_deploy_plugin@0.7.3"
                    step["endpoint_ids"] = [endpointsuuid]
                    # 修改回滚的延时为原来的2倍
                #if step.get("name") == "服务无异常确认继续":
                #    for step in job.get("steps", []):
                #        for inp in step.get("inputs", []):
                #            if inp.get("key") == "delay_time":
                #                old_value = int(inp["value"])
                #                inp["value"] = old_value * 2
                if "inputs" in step:
                    for inp in step["inputs"]:
                        # 替换 kubeconfig_endpoint
                        if inp["key"] == "kubeconfig_endpoint":
                            inp["value"] = endpointsuuid
                        # 替换 image_name
                        if (inp["key"] == "target_url" or inp["key"] == "push_url") and inp["value"] == "${ecr_image_host}/${service_name}:uat_${image_tag}":
                            inp["value"] = f"{image_name}:uat_${{image_tag}}"
                        if (inp["key"] == "target_url" or inp["key"] == "push_url") and inp["value"] == "${ecr_image_host}/${service_name}:${{ jobs.image_tag.outputs.image_tag }}":
                            inp["value"] = f"{image_name}:${{{{ jobs.image_tag.outputs.image_tag }}}}"
                        if inp["key"] == "OFFICIAL_SHELL_SCRIPT_INPUT" and inp["value"] in ("export AWS_DEFAULT_REGION=ap-southeast-1\nexport AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID}\nexport AWS_SECRET_ACCESS_KEY=${AWS_SECRET_ACCESS_KEY}\naws ecr get-login-password --region ap-southeast-1 | docker login --username AWS --password-stdin ${ecr_url}"):
                            inp["value"] = "echo '${acr_password}'| docker login --username ${acr_name} --password-stdin ${acr_url}"
                        if inp["key"] == "pkg_url" and inp["value"] == "https://devrepo.devcloud.ap-southeast-3.huaweicloud.com/DevRepoServer/v1/files/download?filename=${PROJECT_ID}/${service_name}/${env}/deployment.yaml":
                            inp["value"] = "https://devrepo.devcloud.ap-southeast-3.huaweicloud.com/DevRepoServer/v1/files/download?filename=${PROJECT_ID}/${service_name}/${env}/deployment-aliyun.yaml"
                        if inp["key"] == "image_name" and inp["value"] == "${ecr_image_host}/${service_name}":
                            inp["value"] = "${acr_image_host}/${service_name}"
                            #inp["value"] = image_name  #
                        if inp["key"] == "artifact_yaml_path" and inp["value"] == "../share/deployment.yaml":
                            inp["value"] = "../share/deployment-aliyun.yaml"


    definition_str = json.dumps(definition, ensure_ascii=False)
    definition_b64 = base64.b64encode(definition_str.encode("utf-8")).decode("utf-8")
    return definition_b64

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
        sources = data["sources"]
        pipelinename=data["name"]
        endpointsuuid=get_endpoints(endpointsname,project_id, token)
        acr_endpointsuuid = get_endpoints(acr_endpointsname, project_id, token)
        if groupname == "PROD蓝绿":
            definition_b64=format_greenblue(endpointsuuid,acr_endpointsuuid,image_name,definition)
        else:
            definition_b64=format(endpointsuuid,acr_endpointsuuid,image_name,definition)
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
            if item.get("name").strip().startswith(groupname):
                gid = item.get("id")
                return gid
        return None
    else:
        return f"流水线组ID获取失败"

def main(project_id,groupname,pipelinename,endpointsname,acr_endpointsname,image_name,token):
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
                    if pipeline_name.strip().endswith(pipelinename):
                        pipeline_id = pipeline.get("pipeline_id")
                        ShowPipelineDetail(project_id, pipeline_id, endpointsname,acr_endpointsname, image_name, token,groupname)
                    else:
                        warprint (f"流水线组: {groupname} 的 {pipeline_name} 流水线不符合 {pipelinename} 后缀")
        else:
            errprint (f"{pipelinename} 的流水线ID获取失败")
    else:
        errprint (f"流水线组 {groupname} ID获取失败")


if __name__ == '__main__':
    #project_id = sys.argv[1]
    #pipelinename = sys.argv[2]
    #projectlist = {"BP","AP","GP","PG","AL","AS","SP","SOCIAL","USER","RISK","PAYMENT","GAME","MARKETING","BIGDATA","OPERATION","FOUNDATION"}
    projectlist = {"BP"}
    for projectname in projectlist:
        projectid = get_projectid(projectname,init_token())
        #main(projectid, "SERVICE初始化", "-aliyun", "UAT_SG_ACK", "${acr_image_host}/${service_name}", init_token())
        #main(projectid, "UAT滚动", "-aliyun", "UAT_SG_ACK", "ALIYUN_SG_ACR","${acr_image_host}/${service_name}", init_token())
        #main(projectid, "SQL发布", "-aliyun", "PROD_SG_ACK", "ALIYUN_SG_ACR", "${acr_image_host}/${service_name}", init_token())
        main(projectid,"PROD滚动","-aliyun","PROD_SG_ACK", "ALIYUN_SG_ACR","${acr_image_host}/${service_name}",init_token())
        #main(projectid, "PROD蓝绿", "-aliyun", "PROD_SG_ACK", "${acr_image_host}/${service_name}", init_token())


