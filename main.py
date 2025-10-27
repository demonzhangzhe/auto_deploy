import requests
import sys
import shutil
import os
import create_dns,create_nacos,create_setdns,create_component,create_setroute,create_setsvc,bind_base_swimlane,fat_init,release_plans,update_component,safe_request,get_component_id,get_application_id
import logging
import random
import string


# 配置日志
logging.basicConfig(
    filename='mylog.log',      # 输出到文件
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# 初始化token
def init_token():
    url = "https://iam.ap-southeast-3.myhuaweicloud.com/v3/auth/tokens"
    payload = { "auth": {
                    "identity": {
                    "methods": [
                            "password"
                    ],
                    "password": {
                    "user": {
                        "domain": {
                            "name": "Digi_DevOps"
                        },
                    "name": "auto_tool_allan",
                    "password": "Ff9MmEWGlypKO3lzkRgpjfcFh"
                        }
                            }
                                    },
                    "scope": {
                        "project": {
                            "name": "ap-southeast-3"
                        }
                    }
            }}
    '''
    response = safe_request.safe_request("post", url,  json=payload)
    token = response.headers.get('X-Subject-Token')
    return token
    '''
    try:
        response = requests.request("POST", url, json=payload)
        token = response.headers.get('X-Subject-Token')
        return token
    except Exception as e:
        print("请求失败：", e)
        try:
            print("响应内容：", response.text)
        except:
            print("未能获取响应内容")
        return None

# 根据域名称获取域ID
def get_projectid(projectname,AUTH_HEADER):
    url = "https://projectman-ext.ap-southeast-3.myhuaweicloud.com/v4/projects"
    params = {"offset": 0, "limit": 100}
    data = safe_request.safe_request("get", url, headers=AUTH_HEADER, params=params)
    for project in data.get("projects", []):
        pname = project.get("project_name")
        if isinstance(pname, str) and pname.lower() == projectname.lower():
            pid = project["project_id"]
            print(f"{pname} 项目ID获取成功: {pid}")
            logging.info(f"{pname}项目ID获取成功: {pid}")
            return project["project_id"]
    print("未找到匹配的项目名")
    sys.exit(1)


# 获取流水线分组ID
def get_groupid(projectid, env, deploymodel,AUTH_HEADER):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{projectid}/api/pipeline-group/tree"
    params = {}
    data = safe_request.safe_request("get", url, headers=AUTH_HEADER, params=params)
    for group in data:
        groupname = group.get("name", "")
        if isinstance(groupname, str) and groupname.lower().startswith(env.lower()) and deploymodel.lower() in groupname.lower():
            gid = group["id"]
            print(f"{groupname} 的流水线分组ID获取成功:{gid}")
            logging.info(f"{groupname} 的流水线分组ID获取成功:{gid}")
            return group["id"]
        elif isinstance(groupname, str) and groupname.lower().startswith(env.lower()) and env.lower() == "fat":
            gid = group["id"]
            print(f"{groupname} 的流水线分组ID获取成功: {gid}")
            logging.info(f"{groupname} 的流水线分组ID获取成功: {gid}")
            return group["id"]
    print("未找到匹配的流水线组名")
    sys.exit(1)



# 获取名为 service-init 的流水线ID
def get_pipelineid(projectname,projectid,AUTH_HEADER):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{projectid}/api/pipelines/list"
    payload = {"name": "service-init","project_ids": [projectid]}
    data = safe_request.safe_request("post", url, headers=AUTH_HEADER, json=payload)
    if data.get('total') == 1:
        pipelines = data['pipelines'][0]['pipeline_id']
        print(f"{projectname} 下的service-init 流水线ID获取成功: {pipelines}")
        logging.info(f"{projectname} 下的service-init 流水线ID获取成功: {pipelines}")
        return pipelines
    elif data.get('total') == 0:
        print(f"{projectname} 下未找到名为service-init的流水线")
        logging.error(f"{projectname} 下未找到名为service-init的流水线")
        sys.exit(1)
    else:
        logging.error(f"{projectname} 下存在多个service-init的流水线,service-init的流水线每个域只能有一个")
        sys.exit(1)

# 获取cse微服务中心的应用ID
'''
def get_application_id(projectname,Tenant_Pro_Id,AUTH_HEADER):
    url = f"https://servicestage.ap-southeast-3.myhuaweicloud.com/v3/{Tenant_Pro_Id}/cas/applications"
    params = {}
    data = safe_request.safe_request("get", url, headers=AUTH_HEADER, params=params)
    for application in data.get("applications", []):
        aname = application.get("name")
        if isinstance(aname, str) and aname.lower() == projectname.lower():
            aid=application["id"]
            print(f"{aname} 应用ID获取成功: {aid}")
            logging.info(f"{aname} 应用ID获取成功: {aid}")
            return application["id"]
    print("未找到匹配的应用名")
    sys.exit(1)
'''

# 基于模版创建流水线
def createpipeline(pipelinename, projectid, templatesid,env,AUTH_HEADER):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{projectid}/api/pipeline-templates/{templatesid}/create-pipeline"
    if env.lower() == "fat":
        payload = {"name":pipelinename,"is_publish":"false","sources":[{"type":"code","params":{"ssh_git_url":f"git@codehub.devcloud.ap-southeast-3.huaweicloud.com/{projectid}/{pipelinename}.git","git_type":"codehub","default_branch":"master","git_url":f"https://codehub.devcloud.ap-southeast-3.huaweicloud.com/{projectid}/{pipelinename}.git","repo_name":pipelinename}}]}
    elif env.lower() == "uat":
        image_name = pipelinename.split("-", 1)[1]
        payload = {"name":pipelinename,"is_publish":"false","sources":[{"type":"artifact","params":{"artifact_type": "swr","organization": "digi-fat","package_name": f"{image_name}","version": "main","alias": "digi-fat_image"}}]}
    elif env.lower() == "prod":
        image_name = pipelinename.split("-", 1)[1]
        payload = {"name":pipelinename,"is_publish":"false","sources":[{"type":"artifact","params":{"artifact_type": "swr","organization": "digi-uat","package_name": f"{image_name}","version": "main","alias": "digi-uat_image"}}]}
    data = safe_request.safe_request("post", url, headers=AUTH_HEADER, json=payload)
    pipeline_id = data.get("pipeline_id")
    print(f"{pipelinename} 流水线创建成功，pipeline_id: {pipeline_id}")
    logging.info(f"{pipelinename} 流水线创建成功，pipeline_id: {pipeline_id}")
    return pipeline_id

# 将创建的流水线切换到指定分组
def swich_group(projectid, groupid, pipelineid, pipelinename,projectname,AUTH_HEADER):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{projectid}/api/pipeline-group/pipeline/move"
    payload = {
        "group_id": groupid,
        "pipelines": [{
            "pipeline_id": pipelineid,
            "pipeline_name": pipelinename
        }]
    }
    safe_request.safe_request("post", url, headers=AUTH_HEADER, json=payload)
    print(f"{projectname} {pipelinename} 流水线已成功移动到分组")
    logging.info(f"{projectname} {pipelinename} 流水线已成功移动到分组")

# 获取指定环境的流水线的阶段和作业
def get_stage_job(projectname,servicename,projectid,pipelineid,env,AUTH_HEADER):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{projectid}/api/pipelines/{pipelineid}/pipeline-runs/detail"
    params = {}
    data = safe_request.safe_request("get", url, headers=AUTH_HEADER, params=params)
    result = {
        "choose_stages": [],
        "choose_jobs": []
    }
    if env.lower() == "uat":
        env_piple = "UAT"
    elif env.lower() == "prod":
        env_piple = "PROD"
    else:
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
    return(result)

# 初始化service服务
def init_service(projectname,projectid, servicename, env,AUTH_HEADER):
    pipelineid = get_pipelineid(projectname,projectid,AUTH_HEADER)
    stages_job = get_stage_job(projectname,servicename,projectid,pipelineid,env,AUTH_HEADER)
    stage = stages_job["choose_stages"]
    job = stages_job["choose_jobs"]
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{projectid}/api/pipelines/{pipelineid}/run"
    payload = {
        "variables": [{"name": "service_name", "value": servicename}],"choose_jobs": job,"choose_stages": stage}
    safe_request.safe_request("post", url, headers=AUTH_HEADER, json=payload)
    print(f"{projectname}下的{servicename}的servie服务初始化成功")
    logging.info(f"{projectname}下的{servicename}的servie服务初始化成功")
    logging.info(f"{projectname}下的{servicename}的servie服务初始化成功")

# 执行fat环境部署流水线
def start_pipeline(projectid, pipelineid, imagename,AUTH_HEADER):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{projectid}/api/pipelines/{pipelineid}/run"
    payload = {}
    safe_request.safe_request("post", url, headers=AUTH_HEADER, json=payload)
    print(f"成功触发执行流水线")
    logging.info(f"成功触发执行流水线")


# 格式化nacos文件的名称和路径
def rename_txt():
    current_dir = os.getcwd()
    search_dir = current_dir

    # 遍历目录查找包含 "nacos" 的 txt 文件
    for root, dirs, files in os.walk(search_dir):
        for file in files:
            if file.endswith('.txt'):
                full_path = os.path.join(root, file)
                try:
                    with open(full_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        if 'nacos' in content:
                            # 找到目标文件，移动并重命名
                            target_path = os.path.join(current_dir, 'nacos.txt')
                            shutil.move(full_path, target_path)
                            print(f'已将文件 {file} 移动到当前目录并重命名为 nacos.txt')
                            exit(0)
                except Exception as e:
                    print(f'读取文件失败：{full_path}, 错误：{e}')

    print('未找到包含 "nacos" 的 txt 文件。')

# 随机生成版本号
def random_num(flag):

    part1 = ''.join(random.choices('0123456789', k=4))
    part2 = ''.join(random.choices('0123456789', k=4))
    part3 = ''.join(random.choices('0123456789', k=6))
    part4 = ''.join(random.choices(string.ascii_lowercase + string.digits, k=4))
    part5 = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))

    if flag == "component":
        return f"{part1}.{part2}.{part3}"
    elif flag == "route":
        return f"{part4}"
    elif flag == "release":
        return f"{part5}"

# 主函数入口
# 模块调用调试
def run_deploy():
# 接口模式
#def run_deploy(projectname, modelname, env, deploymodel, modeltype):

    token = init_token()
    if not token:
        logging.error("Token 初始化失败，退出执行。")
        sys.exit(1)
    AUTH_HEADER = {
        'X-Auth-Token': token,
        'Content-Type': 'application/json;charset=UTF-8'
    }

    if len(sys.argv) < 6:
        print("Usage: auto_deploy.py <projectname> <modelname> <env> <deploymodel> <modeltype>")
        sys.exit(1)
    # 域名称(bp,ap) 模块名称(c66-gateway-api,b55-gateway-api) 环境(FAT,UAT,PROD) 部署模型(滚动,蓝绿,灰度) 模块端类型(前端,后端)
    projectname, modelname, env, deploymodel, modeltype = sys.argv[1:6]

    #print(f"projectname={projectname}")
    #print(f"modelname={modelname}")
    #print(f"env={env}")
    #print(f"deploymodel={deploymodel}")
    #print(f"modeltype={modeltype}")
    if deploymodel == "rolling":
        deploymodel = "滚动"
    elif deploymodel == "greenbule":
        deploymodel = "蓝绿"
    # 租户项目id新加坡区域
    Tenant_Pro_Id = "efa23b7b6880499abd73a26c8548d57c"
    # 企业项目id
    Enterprise_Project_Id = "0"
    # 前后端ip地址用于调用api创建DNS解析记录绑定
    if modeltype.lower() == "backend":
        dns_ip = "10.131.158.195"
        nacos_content = f"""
server.port = 8080
server.model.name = {modelname} 
        """
    elif modeltype.lower() == "frontend":
        dns_ip = "10.131.159.13"
        nacos_content = f"""
server {{
    listen 8080;
    server_name {modelname}.dgfat.com;
    root /usr/share/nginx/html;
    index index.html;

    location / {{
        try_files $uri $uri/ /index.html;
    }}

    location /staticJs/ {{
        alias /web4upgrade/static/;
    }}
}}
        """
    if modelname.lower().startswith("c66-") and modeltype.lower() == "backend":
        Nacos_Id = "ecb6a768-e8c7-425e-8bb2-0b403c4efa06"
        site = "fat-c66"
        tenant_id = site
    elif modelname.lower().startswith("b55-") and modeltype.lower() == "backend":
        Nacos_Id = "3aaae8e3-a988-4517-b028-48070c8c599b"
        site = "fat-b55"
        tenant_id = site
    elif modelname.lower().startswith("c66-") and modeltype.lower() == "frontend":
        Nacos_Id = "ecb6a768-e8c7-425e-8bb2-0b403c4efa06"
        site = "fat-frontend-c66"
        tenant_id = "8d2404f8-1a98-44f3-901e-ef114eaa8e7c"
    elif modelname.lower().startswith("b55-") and modeltype.lower() == "frontend":
        Nacos_Id = "3aaae8e3-a988-4517-b028-48070c8c599b"
        site = "fat-frontend-b55"
        tenant_id = site
        # 根据不同的发布方式和环境使用不同的流水线模板ID
    if deploymodel == "滚动" and env.lower() == "uat":
        templatesid = "e1f9d2a18a7f4f57b7ad43762618529b"
    elif deploymodel == "滚动" and env.lower() == "prod":
        templatesid = "c5bb33b4609746dc883968c37e8975eb"
    elif deploymodel == "蓝绿" and env.lower() == "uat":
        templatesid = "8f03dbe4a19e44debdf050d045642cc3"
    elif deploymodel == "蓝绿" and env.lower() == "prod":
        templatesid = "4d9884852d0d4a03b35fb294e58d2deb"
    elif env.lower() == "fat" and modeltype.lower() == "backend":
        templatesid = "223b9c1f000147aab3d904c8e1e0b5fe"
    elif env.lower() == "fat" and modeltype.lower() == "frontend":
        templatesid = "0cb4a4500ee84cb994ce61b126e3e4ee"
    App_Gateway_Id = "8373d914-4f47-48d3-bbfb-b629a315bc1e"
    # digi-base项目id用于调用api执行digi-base的fat初始化流水线
    Digi_Base_Id = "c1790a80bff24ef0b2b16c0cfc450361"
    C66_backend_initpiple_id = "303382f112a44960bb08bf16c60d0f42"
    B55_backendx86_initpiple_id = "690bc52cd57c45f08fab635887448dec"
    B55_backendarm_initpiple_id = "7e881cea12314967b6d5dd693e2c61e7"
    C66_frontend_initpiple_id = "dd7d3cb544e447a79910a65d90d01d30"
    B55_frontendx86_initpiple_id = "d0096589cf8f45b0b5bb3b93bb269273"
    B55_frontendarm_initpiple_id = "4a0f916623154b4a820d6eeb9481735b"
    # 环境id用于调用api导入组件
    Env_Id = "95a64989-7e4d-41a3-af48-fc554330a4a8"
    # 泳道组和泳道id用于调用api绑定泳道
    Lane_Group_Id = "d4597876-927e-4abd-bd32-5f3407166d2b"
    Base_Lane_Id = "a859469d-e97c-4066-bff0-89de862fa71c"
    Gray_Lane_Id = "0a883040-6ed7-414a-af7f-e6bafeb4321c"
    # 获取域ID
    projectid = get_projectid(projectname,AUTH_HEADER)
    # 获取应用ID，用于组件导入
    application_id = get_application_id.get_application_id(projectname,Tenant_Pro_Id,AUTH_HEADER['X-Auth-Token'])
    #rename_txt() # 格式化升级单上的nacos配置文件
    # 发送Lark通知
    WEBHOOK_URL = "https://open.larksuite.com/open-apis/bot/v2/hook/d2b25269-eac4-4043-a825-a671f6f3a165"
    CONTENT = f"**部署完成！**\n环境: {env}\n业务线: {projectname}\n模块: {modelname}"
    title = "🐳 新模块部署通知"

    if env.lower() == "fat":
        # fat环境模块创建DNS
        #create_dns.create_dns(modelname, dns_ip, AUTH_HEADER['X-Auth-Token'])
        # fat环境模块创建nacos
        #create_nacos.create_nacos(Tenant_Pro_Id, Enterprise_Project_Id, Nacos_Id, modelname, site, tenant_id, nacos_content, AUTH_HEADER['X-Auth-Token'])
        if modeltype.lower() == "backend":
            # fat环境后端模块应用网关设置域名管理
            #create_setdns.create_setdns(Tenant_Pro_Id, App_Gateway_Id, Enterprise_Project_Id, modelname, AUTH_HEADER['X-Auth-Token'])
            #执行digi-base的初始化流水线
            # fat环境后端模块初始化
            #fat_init.fat_init(Digi_Base_Id, C66_backend_initpiple_id, projectname, modelname, modeltype, site, AUTH_HEADER['X-Auth-Token'])
            # fat环境后端模块应用网关创建服务
            #create_setsvc.create_setsvc(Tenant_Pro_Id, App_Gateway_Id, Enterprise_Project_Id, site, modelname, AUTH_HEADER['X-Auth-Token'])
            # fat环境后端模块应用网关创建路由
            #create_setroute.create_setroute(Tenant_Pro_Id, App_Gateway_Id, Enterprise_Project_Id, modelname, site, random_num("route"), AUTH_HEADER['X-Auth-Token'])
            # fat环境后端模块导入组件
            #component_id = create_component.create_component(Tenant_Pro_Id, modelname, Env_Id, projectname, random_num("component"), Nacos_Id, application_id, AUTH_HEADER['X-Auth-Token'])
            # fat环境后端模块创建发布单绑定Sermant Injector插件并绑定基线泳道
            update_component.get_component_info(Tenant_Pro_Id, modelname, Env_Id, projectname, random_num("release"), random_num("component"), Nacos_Id, Base_Lane_Id, component_id, application_id, AUTH_HEADER['X-Auth-Token'])
            # fat环境后端基于base泳道创建灰度泳道
            release_plans.get_component_info(Tenant_Pro_Id, modelname, Env_Id, projectname, random_num("release"), random_num("component"), Nacos_Id, Base_Lane_Id, Gray_Lane_Id, component_id, application_id, AUTH_HEADER['X-Auth-Token'])
        elif modeltype.lower() == "frontend":
            # fat环境前端模块初始化
            fat_init.fat_init(Digi_Base_Id, C66_frontend_initpiple_id, projectname, modelname, modeltype, site, AUTH_HEADER['X-Auth-Token'])
            # fat环境前端模块导入组件
            create_component.create_component(Tenant_Pro_Id, modelname, Env_Id, projectname, random_num("component"), Nacos_Id, application_id, AUTH_HEADER['X-Auth-Token'])
            # fat环境模块绑定基线泳道
            bind_base_swimlane.get_instance_ids(application_id, Enterprise_Project_Id, Lane_Group_Id, Base_Lane_Id, modelname, projectname, Tenant_Pro_Id, AUTH_HEADER['X-Auth-Token'])

        else:
            logging.error("未知的 modeltype")
            sys.exit(1)
        pipelinename = modelname
    elif env.lower() == "uat":
        pipelinename = f"UAT-{modelname}"
    elif env.lower() == "prod":
        pipelinename = f"PROD-{modelname}"
    else:
        logging.error("env 参数错误")
        sys.exit(1)


    # 获取流水线分组ID,用于切换流水线分组
    groupid = get_groupid(projectid, env, deploymodel,AUTH_HEADER)
    # 创建流水线并获得新创建的流水线ID
    pipelineid = createpipeline(pipelinename, projectid, templatesid,env,AUTH_HEADER)
    # 切换流水线分组
    swich_group(projectid, groupid, pipelineid, pipelinename,projectname,AUTH_HEADER)
    if env.lower() in ["uat", "prod"]:
        url = f"https://devrepo.devcloud.ap-southeast-3.huaweicloud.com/DevRepoServer/v1/files/download?filename={projectid}/{modelname}/{env}/service.yaml"
        params = {}
        #data = safe_request.safe_request("get", url, headers=AUTH_HEADER, params=params)
        response = requests.get(url, headers=AUTH_HEADER, params=params,stream=True, timeout=10)
        if response.status_code == 200:
          # 初始化service服务
            init_service(projectname,projectid, modelname, env,AUTH_HEADER)
        else:
          logging.error("service初始化不能获取到service.yaml文件")
          sys.exit(1)
    #elif env.lower() == "fat":
      #启动新创建的流水线部署
      #start_pipeline(projectid, pipelineid, modelname,AUTH_HEADER)
    # 发送Lark通知
    #send_lark_notification.send_lark_notification(WEBHOOK_URL, CONTENT, title,"False")

if __name__ == '__main__':
    run_deploy()

