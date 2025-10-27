import logging
from typing import Literal
import json
import create_dns,create_nacos,create_setdns,create_component,create_setroute,create_setsvc,bind_base_swimlane,fat_init,release_plans,update_component,send_lark_notification,get_application_id,get_component_id,get_instance_ids,get_groupid,createpipeline,init_service,swich_group,get_projectid,get_stage_job,get_pipelineid,init_token,run_pipeline,random_num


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

class Deployer:

    def __init__(self,user:str,password:str ,token: str = None):
        self.Enterprise_Project_Id = "0"
        self.Tenant_Pro_Id = "efa23b7b6880499abd73a26c8548d57c"
        self.App_Gateway_Id = "8373d914-4f47-48d3-bbfb-b629a315bc1e"
        self.Digi_Base_Id="c1790a80bff24ef0b2b16c0cfc450361"
        self.Env_Id="95a64989-7e4d-41a3-af48-fc554330a4a8"
        self.Lane_Group_Id = "d4597876-927e-4abd-bd32-5f3407166d2b"
        self.Base_Lane_Id = "a859469d-e97c-4066-bff0-89de862fa71c"
        self.Gray_Lane_Id = "0a883040-6ed7-414a-af7f-e6bafeb4321c"
        self.user = user
        self.password = password
        self.token = token or init_token.init_token(user=user, password=password)


    def refresh_token(self):
        logging.info("刷新 token ...")
        self.token = init_token.init_token(user=self.user, password=self.password)

    def _safe_call(self, func, *args, **kwargs):
        result = None
        try:
            result = func(*args, **kwargs, token=self.token)
        except Exception as e:
            msg = str(e)
            if "认证信息过期" in msg or "DEV.00000003" in msg or "SVCSTG.00100401" in msg:
                logging.warning("检测到认证过期，正在刷新 token ...")
                self.refresh_token()
                return func(*args, **kwargs, token=self.token)
            raise

        # 如果返回 dict 并且 error_code 表示认证过期
        if isinstance(result, dict) and result.get("error_code") in ("DEV.00000003", "SVCSTG.00100401"):
            logging.warning("检测到认证过期2，正在刷新 token ...")
            self.refresh_token()
            return func(*args, **kwargs, token=self.token)

        return result

    def get_application_id(self,projectname):
        """
        获取应用ID
        :param projectname: 域名称
        :return: 应用ID
        """
        try:
            #application_id = get_application_id.get_application_id(projectname,self.Tenant_Pro_Id,self.token)
            application_id = self._safe_call(get_application_id.get_application_id,projectname,self.Tenant_Pro_Id)
            logger.info(f"{projectname} 的应用ID: {application_id}")
            return application_id
        except Exception as e:
            logger.info(f"{application_id}: {e}")
            raise


    def get_component_id(self,projectname,modelname):
        """
        获取组件ID
        :param modelname: 模块名称
        :param projectname: 域名称
        :return: 组件ID
        """
        try:
            #application_id = get_application_id.get_application_id(projectname,self.Tenant_Pro_Id,self.token)
            application_id = self._safe_call(get_application_id.get_application_id, projectname, self.Tenant_Pro_Id)
            logger.info(f"{projectname} 的项目ID: {application_id}")
            #return application_id
        except Exception as e:
            logger.info(f"{application_id}: {e}")
            raise
        try:
            #component_id = get_component_id.get_component_id(modelname,self.Tenant_Pro_Id,application_id,self.token)
            component_id = self._safe_call(get_component_id.get_component_id,modelname,self.Tenant_Pro_Id,application_id)
            logger.info(f"{modelname} 的组件ID:{component_id}")
            return component_id
        except Exception as e:
            logger.info(f"{component_id}: {e}")
            raise

    def get_projectid(self,projectname):
        """
        获取项目ID
        :return:
        """
        try:
            #project_id = get_projectid.get_projectid(projectname,self.token)
            project_id = self._safe_call(get_projectid.get_projectid,projectname)
            logger.info(f"{projectname} 的项目ID: {project_id}")
            return project_id
        except Exception as e:
            logger.info(f"{project_id}: {e}")
            raise

    def get_groupid(self,projectname,env,deploymodel):
        """
        获取流水线组ID
        :return:
        """
        try:
            #project_id = get_projectid.get_projectid(projectname,self.token)
            project_id = self._safe_call(get_projectid.get_projectid,projectname)
            logger.info(f"{projectname} 的项目ID: {project_id}")
        except Exception as e:
            logger.info(f"{project_id}: {e}")
            raise
        try:
            #group_id = get_groupid.get_groupid(project_id,env,deploymodel,self.token)
            group_id = self._safe_call(get_groupid.get_groupid,project_id,env,deploymodel)
            logger.info(f"{projectname} 的项目ID: {group_id}")
            return group_id
        except Exception as e:
            logger.info(f"{group_id}: {e}")
            raise

    def get_instance_ids(self,projectname,modelname):
        """
        获取组件实例id
        :param modelname: 模块名称
        :return: 组件实例ID
        """
        try:
            application_id = self._safe_call(get_application_id.get_application_id, projectname, self.Tenant_Pro_Id)
            logger.info(f"{projectname} 的应用ID: {application_id}")
        except Exception as e:
            logger.info(f"{application_id}: {e}")
            raise
        try:
            instance_ids = self._safe_call(get_instance_ids.get_instance_ids,application_id,modelname)
            logger.info(f"{modelname} 的组件实例ID: {instance_ids}")
            return instance_ids
        except Exception as e:
            logger.info(f"{instance_ids}: {e}")
            raise

    def get_pipelineid(self,projectname,deploymodel,env,modelname,modeltype):
        """

        :return:
        """
        if deploymodel == "rolling" and env.lower() == "uat":
            deploymodel = "滚动"
            pipelinename = f"UAT-{modelname}"
        elif deploymodel == "rolling" and env.lower() == "prod":
            deploymodel = "滚动"
            pipelinename = f"PROD-{modelname}"
        elif deploymodel == "greenbule" and env.lower() == "uat":
            deploymodel = "蓝绿"
            pipelinename = f"UAT-{modelname}"
        elif deploymodel == "greenbule" and env.lower() == "prod":
            deploymodel = "蓝绿"
            pipelinename = f"PROD-{self.modelname}"
        elif env.lower() == "fat" and self.modeltype.lower() == "backend":
            pipelinename = modelname
        elif env.lower() == "fat" and modeltype.lower() == "frontend":
            pipelinename = modelname

        try:
            #project_id = get_projectid.get_projectid(projectname,self.token)
            project_id = self._safe_call(get_projectid.get_projectid,projectname)
            logger.info(f"{projectname} 的项目ID: {project_id}")
        except Exception as e:
            logger.info(f"{project_id}: {e}")
            raise
        try:
            #pipeline_id = get_pipelineid.get_pipelineid(projectname,project_id,pipelinename,self.token)
            pipeline_id = self._safe_call(get_pipelineid.get_pipelineid,projectname,project_id,pipelinename)
            logger.info(f"{projectname} 的流水线ID: {pipeline_id}")
            return pipeline_id
        except Exception as e:
            logger.info(f"{pipeline_id}: {e}")
            raise

    def get_stage_job(self,projectname,modelname,env,deploymodel,modeltype):
        """

        :return:
        """
        if deploymodel == "rolling" and env.lower() == "uat":
            deploymodel = "滚动"
            pipelinename = f"UAT-{modelname}"
        elif deploymodel == "rolling" and env.lower() == "prod":
            deploymodel = "滚动"
            pipelinename = f"PROD-{modelname}"
        elif deploymodel == "greenbule" and env.lower() == "uat":
            deploymodel = "蓝绿"
            pipelinename = f"UAT-{modelname}"
        elif deploymodel == "greenbule" and env.lower() == "prod":
            deploymodel = "蓝绿"
            pipelinename = f"PROD-{self.modelname}"
        elif env.lower() == "fat" and self.modeltype.lower() == "backend":
            pipelinename = modelname
        elif env.lower() == "fat" and modeltype.lower() == "frontend":
            pipelinename = modelname
        try:
            #project_id = get_projectid.get_projectid(projectname,self.token)
            project_id = self._safe_call(get_projectid.get_projectid,projectname)
            logger.info(f"{projectname} 的项目ID: {project_id}")
            return project_id
        except Exception as e:
            logger.info(f"{project_id}: {e}")
            raise
        try:
            #pipeline_id = get_pipelineid.get_pipelineid(projectname,project_id,pipelinename,self.token)
            pipeline_id = self._safe_call(get_pipelineid.get_pipelineid,projectname,project_id,pipelinename)
            logger.info(f"{pipelinename} 的流水线ID: {pipeline_id}")
            return pipeline_id
        except Exception as e:
            logger.info(f"{pipeline_id}: {e}")
            raise
        try:
            #stage_job = get_stage_job.get_stage_job(projectname, modelname, project_id, pipeline_id, env, self.token)
            stage_job = self._safe_call(get_stage_job.get_stage_job,projectname, modelname, project_id, pipeline_id, env)
            logger.info(f"{pipelinename} 的流水线的stageID: {stage_job}")
            return stage_job
        except Exception as e:
            logger.info(f"{stage_job}: {e}")
            raise

    def create_dns(self,modeltype = str,modelname = str,projectname = str):
        """
        华为云公网DNS创建公网地址解析。
        :param modelname: 模块名称
        :return: None
        """

        if modeltype.lower() == "frontend":
            dns_ip = "10.131.159.13"
        elif modeltype.lower() == "backend":
            dns_ip = "10.131.158.195"
        try:
            #data=create_dns.create_dns(projectname,modelname,dns_ip,self.token)
            data = self._safe_call(create_dns.create_dns,projectname,modelname,dns_ip)
            logger.info(f"{data}")
            return data
        except Exception as e:
            logger.info(f"{data}: {e}")
            raise


    def create_nacos(self,modeltype = str,modelname = str):
        """
        创建CSE微服务中心的配置中心的Nacos配置
        :param modelname: 模块名称
        :return: None
        """

        if modelname.lower().startswith("c66-") and modeltype.lower() == "backend":
            Nacos_Id = "ecb6a768-e8c7-425e-8bb2-0b403c4efa06"
            site = "fat-c66"
            tenant_id = site
            nacos_content = f"""
server.port = 8080
server.model.name = {modelname} 
                    """
        elif modelname.lower().startswith("b55-") and modeltype.lower() == "backend":
            Nacos_Id = "3aaae8e3-a988-4517-b028-48070c8c599b"
            site = "fat-b55"
            tenant_id = site
            nacos_content = f"""
server.port = 8080
server.model.name = {modelname} 
                    """
        elif modelname.lower().startswith("c66-") and modeltype.lower() == "frontend":
            Nacos_Id = "ecb6a768-e8c7-425e-8bb2-0b403c4efa06"
            site = "fat-frontend-c66"
            tenant_id = "8d2404f8-1a98-44f3-901e-ef114eaa8e7c"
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
        elif modelname.lower().startswith("b55-") and modeltype.lower() == "frontend":
            Nacos_Id = "3aaae8e3-a988-4517-b028-48070c8c599b"
            site = "fat-frontend-b55"
            tenant_id = site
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
        try:
            data = self._safe_call(create_nacos.create_nacos,self.Tenant_Pro_Id, self.Enterprise_Project_Id,Nacos_Id, modelname, site, tenant_id, nacos_content)
            logger.info(f"{data}")
            return data
        except Exception as e:
            logger.info(f"{data}: {e}")
            raise


    def create_setdns(self,modelname = str):
        """
        创建CSE微服务中心的应用网关的域名配置
        :param modelname: 模块名称
        :return: None
        """
        try:
            #data=create_setdns.create_setdns(self.Tenant_Pro_Id, self.App_Gateway_Id, self.Enterprise_Project_Id,modelname,self.token)
            data = self._safe_call(create_setdns.create_setdns,self.Tenant_Pro_Id, self.App_Gateway_Id, self.Enterprise_Project_Id,modelname)
            logger.info(f"{data}")
            return data
            #logger.info(f"{self.projectname} 域的 {self.modelname} 模块创建CSE微服务中心的应用网关的域名配置成功")
        except Exception as e:
            logger.info(f"{data}: {e}")
            #logger.error(f"{self.projectname} 域的 {self.modelname} 模块创建CSE微服务中心的应用网关的域名配置失败: {e}")
            raise


    def digi_base_init(self,projectname,modelname,modeltype):
        """
        digi-base流水线模块初始化
        :param modelname: 模块名称
        :param modeltype: 模块类型
        :param projectname: 域名称
        :return: None
        """
        if modelname.lower().startswith("c66-") and modeltype.lower() == "backend":
            site = "fat-c66"
            pipeline_id = "303382f112a44960bb08bf16c60d0f42"
        elif modelname.lower().startswith("b55-") and modeltype.lower() == "backend":
            site = "fat-b55"
            pipeline_id = "690bc52cd57c45f08fab635887448dec"  # B55_backendx86_initpiple_id
            #pipeline_id = "7e881cea12314967b6d5dd693e2c61e7"  # B55_backendarm_initpiple_id
        elif modelname.lower().startswith("c66-") and modeltype.lower() == "frontend":
            site = "fat-frontend-c66"
            pipeline_id = "dd7d3cb544e447a79910a65d90d01d30"
        elif modelname.lower().startswith("b55-") and modeltype.lower() == "frontend":
            site = "fat-frontend-b55"
            pipeline_id = "d0096589cf8f45b0b5bb3b93bb269273"  # B55_frontendx86_initpiple_id
            #pipeline_id = "4a0f916623154b4a820d6eeb9481735b" #B55_frontendarm_initpiple_id
        try:
            #data=fat_init.fat_init(self.Digi_Base_Id,pipeline_id, projectname, modelname, modeltype,site,self.token)
            data = self._safe_call(fat_init.fat_init,self.Digi_Base_Id,pipeline_id, projectname, modelname, modeltype,site)
            logger.info(f"{data}")
            return data
            #logger.info(f"{self.projectname} 域的 {self.modelname} 模块digi-base流水线模块初始化成功")
        except Exception as e:
            logger.info(f"{data}: {e}")
            #logger.error(f"{self.projectname} 域的 {self.modelname} 模块digi-base流水线模块初始化失败: {e}")
            raise



    def create_setsvc(self,modelname,modeltype):
        """
        创建CSE微服务中心的应用网关的服务管理
        :param modelname: 模块名称
        :return: None
        """
        if modelname.lower().startswith("c66-") and modeltype.lower() == "backend":
            site = "fat-c66"
        elif modelname.lower().startswith("b55-") and modeltype.lower() == "backend":
            site = "fat-b55"
        elif modelname.lower().startswith("c66-") and modeltype.lower() == "frontend":
            site = "fat-frontend-c66"
        elif modelname.lower().startswith("b55-") and modeltype.lower() == "frontend":
            site = "fat-frontend-b55"
        try:
            #data=create_setsvc.create_setsvc(self.Tenant_Pro_Id, self.App_Gateway_Id, self.Enterprise_Project_Id, site, modelname,self.token)
            data = self._safe_call(create_setsvc.create_setsvc,self.Tenant_Pro_Id, self.App_Gateway_Id, self.Enterprise_Project_Id, site, modelname)
            logger.info(f"{data}")
            return data
            #logger.info(f"{self.projectname} 域的 {self.modelname} 模块创建CSE微服务中心的应用网关的服务管理成功")
        except Exception as e:
            logger.info(f"{data}: {e}")
            #logger.error(f"{self.projectname} 域的 {self.modelname} 模块创建CSE微服务中心的应用网关的服务管理失败: {e}")
            raise


    def create_setroute(self,modelname,modeltype):
        """"
        创建CSE微服务中心的应用网关的路由管理
        :param modelname: 模块名称
        :return: None
        """
        if modelname.lower().startswith("c66-") and modeltype.lower() == "backend":
            site = "fat-c66"
        elif modelname.lower().startswith("b55-") and modeltype.lower() == "backend":
            site = "fat-b55"
        elif modelname.lower().startswith("c66-") and modeltype.lower() == "frontend":
            site = "fat-frontend-c66"
        elif modelname.lower().startswith("b55-") and modeltype.lower() == "frontend":
            site = "fat-frontend-b55"
        try:
            #data=create_setroute.create_setroute(self.Tenant_Pro_Id, self.App_Gateway_Id, self.Enterprise_Project_Id,modelname,site,random_num.random_num("route"),self.token)
            data = self._safe_call(create_setroute.create_setroute,self.Tenant_Pro_Id, self.App_Gateway_Id, self.Enterprise_Project_Id,modelname,site,random_num.random_num("route"))
            logger.info(f"{data}")
            return data
            #logger.info(f"{self.projectname} 域的 {self.modelname} 模块创建CSE微服务中心的应用网关的路由管理成功")
        except Exception as e:
            logger.info(f"{data}: {e}")
            #logger.error(f"{self.projectname} 域的 {self.modelname} 模块创建CSE微服务中心的应用网关的路由管理失败: {e}")
            raise


    def import_component(self,projectname,modelname,modeltype):
        """
        在应用管理和运维平台中导入组件,前端模块需要
        调用 get_application_id 获取 application_id ,再通过 modelname 和 modeltype 筛选出 Nacos_Id 和调用 random_num 下的 random_num("component") 随机生成组件版本号.
        再通过 Tenant_Pro_Id,modelname, Env_Id,projectname, random_num.random_num("component"),Nacos_Id, application_id,为入参.调用 create_component 在应用管理和运维平台中导入组件
        :param modelname: 模块名称
        :param projectname: 域名称
        :return: None
        """
        if modelname.lower().startswith("c66-") and modeltype.lower() == "backend":
            Nacos_Id = "ecb6a768-e8c7-425e-8bb2-0b403c4efa06"
        elif modelname.lower().startswith("b55-") and modeltype.lower() == "backend":
            Nacos_Id = "3aaae8e3-a988-4517-b028-48070c8c599b"
        elif modelname.lower().startswith("c66-") and modeltype.lower() == "frontend":
            Nacos_Id = "ecb6a768-e8c7-425e-8bb2-0b403c4efa06"
        elif modelname.lower().startswith("b55-") and modeltype.lower() == "frontend":
            Nacos_Id = "3aaae8e3-a988-4517-b028-48070c8c599b"
        try:
            #application_id = get_application_id.get_application_id(projectname,self.Tenant_Pro_Id,self.token)
            application_id = self._safe_call(get_application_id.get_application_id,projectname,self.Tenant_Pro_Id)
            logger.info(f"{application_id}")
            #return application_id
        except Exception as e:
            logger.info(f"{application_id}: {e}")
            raise
        try:
            #data=create_component.create_component(self.Tenant_Pro_Id,modelname, self.Env_Id,projectname,random_num.random_num("component"), Nacos_Id, application_id,self.token)
            data = self._safe_call(create_component.create_component,self.Tenant_Pro_Id,modelname, self.Env_Id,projectname,random_num.random_num("component"), Nacos_Id, application_id)
            logger.info(f"组件导入成功,组件ID:{data}")
            return data
        except Exception as e:
            logger.info(f"{data}: {e}")
            raise


    def bind_base_swimlane(self,modelname,projectname):
        """
        在应用管理和运维平台中将组件绑定基线泳道,前端模块导入组件后执行
        :param modelname: 模型名称
        :param projectname: 域名称
        :return: None
        """
        try:
            #application_id = get_application_id.get_application_id(projectname, self.Tenant_Pro_Id, self.token)
            application_id = self._safe_call(get_application_id.get_application_id, projectname, self.Tenant_Pro_Id)
            logger.info(f"{projectname} 的应用ID: {application_id}")
        except Exception as e:
            logger.info(f"{application_id}: {e}")
            raise
        try:
            instance_ids = self._safe_call(get_instance_ids.get_instance_ids,application_id,modelname)
            logger.info(f"{modelname} 的组件实例ID: {instance_ids}")
        except Exception as e:
            logger.info(f"{instance_ids}: {e}")
            raise
        try:
            #data=bind_base_swimlane.bind_base_swimlane(self.Tenant_Pro_Id,self.Lane_Group_Id,self.Base_Lane_Id,instance_ids,modelname,self.token)
            data = self._safe_call(bind_base_swimlane.bind_base_swimlane,self.Tenant_Pro_Id,self.Lane_Group_Id,self.Base_Lane_Id,instance_ids,modelname)
            logger.info(f"{projectname} 域的 {modelname} 模块在应用管理和运维平台中绑定基线泳道成功")
            return data
        except Exception as e:
            logger.info(f"{data}: {e}")
            raise


    def update_component(self,projectname,modelname,modeltype):
        """
        在应用管理和运维平台中更新已经导入的组件，为了绑定Sermant Injector插件并绑定基线泳道,后端模块需要
        通过projectname和Tenant_Pro_Id 作为入参参数调用 get_application_id 模块,查询出 application_id.再用Tenant_Pro_Id, modelname, Env_Id, projectname,random_num.random_num("component"), Nacos_Id, application_id调用
        :param modelname: 模块名称
        :param projectname: 域名称
        :return: None
        """
        if modelname.lower().startswith("c66-") and modeltype.lower() == "backend":
            Nacos_Id = "ecb6a768-e8c7-425e-8bb2-0b403c4efa06"
        elif modelname.lower().startswith("b55-") and modeltype.lower() == "backend":
            Nacos_Id = "3aaae8e3-a988-4517-b028-48070c8c599b"
        elif modelname.lower().startswith("c66-") and modeltype.lower() == "frontend":
            Nacos_Id = "ecb6a768-e8c7-425e-8bb2-0b403c4efa06"
        elif modelname.lower().startswith("b55-") and modeltype.lower() == "frontend":
            Nacos_Id = "3aaae8e3-a988-4517-b028-48070c8c599b"
        try:
            #application_id = get_application_id.get_application_id(projectname, self.Tenant_Pro_Id,self.token)
            application_id = self._safe_call(get_application_id.get_application_id, projectname, self.Tenant_Pro_Id)
            logger.info(f"应用ID获取成功:{application_id}")
        except Exception as e:
            logger.info(f"{application_id}: {e}")
            raise
        try:
            #component_id = get_component_id.get_component_id(modelname,self.Tenant_Pro_Id,application_id,self.token)
            component_id = self._safe_call(get_component_id.get_component_id,modelname,self.Tenant_Pro_Id,application_id)
            logger.info(f"组件ID获取成功:{component_id}")
        except Exception as e:
            logger.info(f"{component_id}: {e}")
            raise
        try:
            #data=update_component.get_component_info(self.Tenant_Pro_Id,modelname, self.Env_Id,projectname, random_num.random_num("release"), random_num.random_num("component"),Nacos_Id, self.Base_Lane_Id,component_id, application_id,self.token)
            data = self._safe_call(update_component.get_component_info,self.Tenant_Pro_Id,modelname, self.Env_Id,projectname, random_num.random_num("release"), random_num.random_num("component"),Nacos_Id, self.Base_Lane_Id,component_id, application_id)
            logger.info(f"{data}")
            return data
        except Exception as e:
            logger.info(f"{data}: {e}")
            raise


    def release_plans(self, projectname, modelname, modeltype):
        """
        在应用管理和运维平台中创建发布单并执行.克隆基线泳道到灰度泳道，后端模块更新组件后需要
        :param modelname: 模块名称
        :param projectname: 域名称
        :return: None
        """
        if modelname.lower().startswith("c66-") and modeltype.lower() == "backend":
            Nacos_Id = "ecb6a768-e8c7-425e-8bb2-0b403c4efa06"
        elif modelname.lower().startswith("b55-") and modeltype.lower() == "backend":
            Nacos_Id = "3aaae8e3-a988-4517-b028-48070c8c599b"
        elif modelname.lower().startswith("c66-") and modeltype.lower() == "frontend":
            Nacos_Id = "ecb6a768-e8c7-425e-8bb2-0b403c4efa06"
        elif modelname.lower().startswith("b55-") and modeltype.lower() == "frontend":
            Nacos_Id = "3aaae8e3-a988-4517-b028-48070c8c599b"
        try:
            #application_id = get_application_id.get_application_id(projectname,self.Tenant_Pro_Id,self.token)
            application_id = self._safe_call(get_application_id.get_application_id, projectname, self.Tenant_Pro_Id)
            logger.info(f"应用ID获取成功:{application_id}")
        except Exception as e:
            logger.info(f"{application_id}: {e}")
            raise
        try:
            #component_id = get_component_id.get_component_id(modelname,self.Tenant_Pro_Id,application_id,self.token)
            component_id = self._safe_call(get_component_id.get_component_id,modelname,self.Tenant_Pro_Id,application_id)
            logger.info(f"组件ID获取成功:{component_id}")
        except Exception as e:
            logger.info(f"{component_id}: {e}")
            raise
        try:
            #data=release_plans.get_component_info(self.Tenant_Pro_Id,modelname, self.Env_Id,projectname, random_num.random_num("release"), random_num.random_num("component"),Nacos_Id,self.Base_Lane_Id, self.Gray_Lane_Id,component_id,application_id,self.token)
            data = self._safe_call(release_plans.get_component_info,self.Tenant_Pro_Id,modelname, self.Env_Id,projectname, random_num.random_num("release"), random_num.random_num("component"),Nacos_Id,tenant_id,self.Base_Lane_Id, self.Gray_Lane_Id,component_id,application_id)
            logger.info(f"{data}")
            return data
        except Exception as e:
            logger.info(f"{data}: {e}")
            raise

    def create_pipeline(self,projectname,env,deploymodel,modelname,modeltype):
        """
        创建新模块部署流水线
        :param projectname: 域名称
        :param env: 部署环境
        :param deploymodel 部署流水线部署方式(rolling,greenbule,gray)
        :return: None
        """
        if deploymodel == "rolling" and env.lower() == "uat":
            templatesid = "e1f9d2a18a7f4f57b7ad43762618529b"
            deploymodel = "滚动"
            pipelinename = f"UAT-{modelname}"
        elif deploymodel == "rolling" and env.lower() == "prod":
            templatesid = "c5bb33b4609746dc883968c37e8975eb"
            deploymodel = "滚动"
            pipelinename = f"PROD-{modelname}"
        elif deploymodel == "greenbule" and env.lower() == "uat":
            templatesid = "8f03dbe4a19e44debdf050d045642cc3"
            deploymodel = "蓝绿"
            pipelinename = f"UAT-{modelname}"
        elif deploymodel == "greenbule" and env.lower() == "prod":
            templatesid = "4d9884852d0d4a03b35fb294e58d2deb"
            deploymodel = "蓝绿"
            pipelinename = f"PROD-{modelname}"
        elif env.lower() == "fat" and modeltype.lower() == "backend":
            templatesid = "223b9c1f000147aab3d904c8e1e0b5fe"
            pipelinename = modelname
        elif env.lower() == "sql" and modeltype.lower() == "backend":
            templatesid = "4a18b27cc2654dd0891e5b82f90db6d0"
            pipelinename = f"sql-release-{modelname}"
        elif env.lower() == "fat" and modeltype.lower() == "frontend":
            templatesid = "0cb4a4500ee84cb994ce61b126e3e4ee"
            pipelinename = modelname
        try:
            #project_id = get_projectid.get_projectid(projectname,self.token)
            project_id = self._safe_call(get_projectid.get_projectid,projectname)
            logger.info(f"{project_id}")
        except Exception as e:
            logger.info(f"{project_id}: {e}")
            raise
        try:
            #group_id = get_groupid.get_groupid(project_id,env,deploymodel,self.token)
            group_id = self._safe_call(get_groupid.get_groupid,project_id,env,deploymodel)
            logger.info(f"{group_id}")
        except Exception as e:
            logger.info(f"{group_id}: {e}")
            raise
        try:
            #pipeline_id = createpipeline.createpipeline(pipelinename,project_id,templatesid,env,self.token)
            pipeline_id = self._safe_call(createpipeline.createpipeline,pipelinename,project_id,templatesid,env)
            logger.info(f"{pipeline_id}")
        except Exception as e:
            logger.info(f"{pipeline_id}: {e}")
            raise
        try:
            #data=swich_group.swich_group(project_id,group_id,pipeline_id,pipelinename,projectname,self.token)
            data = self._safe_call(swich_group.swich_group,project_id,group_id,pipeline_id,pipelinename,projectname)
            logger.info(f"{data}")
            return data
        except Exception as e:
            logger.info(f"{data}: {e}")
            raise


    def init_service(self,projectname,modelname,env):
        """
        执行init_service初始化流水线在K8S上创建svc
        :param projectname: 域名称
        :param modelname: 模块名称
        :param env: 部署环境
        :return: None
        """
        modelname = modelname.lower()
        try:
            #project_id = get_projectid.get_projectid(projectname,self.token)
            project_id = self._safe_call(get_projectid.get_projectid,projectname)
            logger.info(f"{project_id}")
        except Exception as e:
            logger.info(f"{project_id}: {e}")
            raise
        try:
            #pipeline_id = get_pipelineid.get_pipelineid(projectname,project_id,"service-init",self.token)
            pipeline_id = self._safe_call(get_pipelineid.get_pipelineid,projectname,project_id,"service-init")
            logger.info(f"{pipeline_id}")
        except Exception as e:
            logger.info(f"{pipeline_id}: {e}")
            raise
        try:
            #stages_job = get_stage_job.get_stage_job(projectname,modelname,project_id,pipeline_id,env,self.token)
            stages_job = self._safe_call(get_stage_job.get_stage_job,projectname,modelname,project_id,pipeline_id,env)
            stage = stages_job["choose_stages"]
            job = stages_job["choose_jobs"]
            logger.info(f"{stages_job}")
        except Exception as e:
            logger.info(f"{stages_job}: {e}")
            raise
        try:
            #data=init_service.init_service(pipeline_id,projectname, project_id,modelname,env, stage,job,self.token)
            data = self._safe_call(init_service.init_service,pipeline_id,projectname, project_id,modelname,env, stage,job)
            logger.info(f"{data}")
            return data
        except Exception as e:
            logger.info(f"{data}: {e}")
            raise


    def run_pipeline(self,env,projectname,modelname,pipelinename,version):
        """
        运行流水线
        :param projectname: 域名称
        :param env: 部署环境
        :return: None
        """
        if self.env.lower() == "uat" or self.env.lower() == "149-gli":
            alias = "digi-fat"
        elif self.env.lower() == "prod":
            alias = "digi-uat"
        else:
            alias = "fat"
        try:
            #project_id = get_projectid.get_projectid(projectname,self.token)
            project_id = self._safe_call(get_projectid.get_projectid,projectname)
            logger.info(f"{project_id}")
        except Exception as e:
            logger.info(f"{project_id}: {e}")
            raise
        try:
            #pipeline_id = get_pipelineid.get_pipelineid(projectname, project_id,pipelinename,self.token)
            pipeline_id = self._safe_call(get_pipelineid.get_pipelineid,projectname, project_id,pipelinename)
            logger.info(f"{pipeline_id}")
        except Exception as e:
            logger.info(f"{pipeline_id}: {e}")
            raise
        try:
            #data=run_pipeline.run_pipeline(project_id, pipeline_id,modelname,version,alias,pipelinename,self.token)
            data = self._safe_call(run_pipeline.run_pipeline,project_id, pipeline_id,modelname,version,alias,pipelinename)
            logger.info(f"{data}")
        except Exception as e:
            logger.info(f"{data}: {e}")
            raise

    def init_uat_prod(self,projectname,env,deploymodel,modelname,modeltype):
        """
        初始化uat和生产环境，根据流水线模版创建流水线,然后执行init_service初始化svc
        :param projectname: 域名称
        :param env: 部署环境
        :param deploymodel: 部署方式
        :param modelname: 新模块名称
        :return: None
        """
        projectname = projectname.lower()
        modelname = modelname.lower()
        modeltype = modeltype.lower()
        deploymodel = deploymodel.lower()
        env = env.lower()
        if deploymodel == "rolling" and env == "uat":
            templatesid = "e1f9d2a18a7f4f57b7ad43762618529b"
            deploymodel = "滚动"
            pipelinename = f"UAT-{modelname}"
        elif deploymodel == "rolling" and env == "prod":
            templatesid = "c5bb33b4609746dc883968c37e8975eb"
            deploymodel = "滚动"
            pipelinename = f"PROD-{modelname}"
        elif deploymodel == "greenbule" and env == "uat":
            templatesid = "8f03dbe4a19e44debdf050d045642cc3"
            deploymodel = "蓝绿"
            pipelinename = f"UAT-GREENBLUE-{modelname}"
        elif deploymodel == "greenbule" and env == "prod":
            templatesid = "4d9884852d0d4a03b35fb294e58d2deb"
            deploymodel = "蓝绿"
            pipelinename = f"PROD-GREENBLUE-{modelname}"


        try:
            projectid = self._safe_call(get_projectid.get_projectid,projectname)
            groupid = self._safe_call(get_groupid.get_groupid,projectid, env,deploymodel)
            pipelineid = self._safe_call(createpipeline.createpipeline,pipelinename, projectid, templatesid, env)
            self._safe_call(swich_group.swich_group,projectid, groupid, pipelineid, pipelinename, projectname)
            pipelineid = self._safe_call(get_pipelineid.get_pipelineid,projectname,projectid,"service-init")
            stages_job = self._safe_call(get_stage_job.get_stage_job,projectname,modelname,projectid,pipelineid,env)
            stage = stages_job["choose_stages"]
            job = stages_job["choose_jobs"]
            self._safe_call(init_service.init_service,pipelineid,projectname, projectid, modelname,env, stage,job)
            logger.info(f"{env} 环境的 {projectname} 域的 {modelname} 模块创建流水线和初始化成功")
        except Exception as e:
            logger.error(f"{env} 环境的 {projectname} 域的 {modelname} 模块创建流水线和初始化失败: {e}")
            raise

    def deploy_fat(self, projectname, modelname, modeltype, deploymodel):
        """
        全流程部署 FAT 环境
        :param projectname: 域名称
        :param deploymodel: 部署方式
        :param modelname: 新模块名称
        :param modeltype: 模块类型
        :return: None
        """
        projectname, modelname, modeltype, deploymodel = (
            projectname.lower(),
            modelname.lower(),
            modeltype.lower(),
            deploymodel.lower(),
        )
        env = "fat"

        # === 1. 获取配置 ===
        config = self._get_fat_config(modelname, modeltype)
        if not config:
            raise ValueError(f"不支持的模块: {modelname}, {modeltype}")
        logger.info(f"部署配置: {config}")

        # === 2. 应用 ID ===
        application_id = self._safe_exec(
            get_application_id.get_application_id, projectname, self.Tenant_Pro_Id, name="应用ID"
        )

        # === 3. DNS & Nacos ===
        self._safe_exec(create_dns.create_dns, projectname, modelname, config["dns_ip"], name="DNS")
        self._safe_exec(
            create_nacos.create_nacos,
            self.Tenant_Pro_Id,
            self.Enterprise_Project_Id,
            config["Nacos_Id"],
            modelname,
            config["site"],
            config["tenant_id"],
            config["nacos_content"],
            name="Nacos"
        )

        # === 4. backend / frontend 特有逻辑 ===
        if modeltype == "backend":
            self._deploy_backend(config, projectname, modelname, application_id)
            #self.create_pipeline(projectname,"sql",deploymodel,modelname,modeltype)
        elif modeltype == "frontend":
            self._deploy_frontend(config, projectname, modelname, application_id)
        '''
        # === 5. 项目组 & 流水线 ===
        project_id = self._safe_exec(get_projectid.get_projectid, projectname, name="项目ID")
        group_id = self._safe_exec(get_groupid.get_groupid, project_id, env, deploymodel, name="分组ID")
        pipeline_id = self._safe_exec(
            createpipeline.createpipeline, config["pipelinename"], project_id, config["templatesid"], env, name="流水线"
        )
        
        return self._safe_exec(
            swich_group.swich_group, project_id, group_id, pipeline_id, config["pipelinename"], projectname, name="切换分组"
        )
        '''
    # === backend 专属逻辑 ===
    def _deploy_backend(self, config, projectname, modelname, application_id):
        """后端模块的 FAT 部署流程"""
        site = config["site"]
        pipeline_id = config["pipeline_id"]
        Nacos_Id = config["Nacos_Id"]
        tenant_id = config["tenant_id"]

        self._safe_exec(create_setdns.create_setdns,
                        self.Tenant_Pro_Id, self.App_Gateway_Id, self.Enterprise_Project_Id, modelname, name="SetDNS")

        self._safe_exec(fat_init.fat_init,
                        self.Digi_Base_Id, pipeline_id, projectname, modelname, "backend", site, name="初始化")

        self._safe_exec(create_setsvc.create_setsvc,
                        self.Tenant_Pro_Id, self.App_Gateway_Id, self.Enterprise_Project_Id, site, modelname, name="SetSVC")

        self._safe_exec(create_setroute.create_setroute,
                        self.Tenant_Pro_Id, self.App_Gateway_Id, self.Enterprise_Project_Id,
                        modelname, site, random_num.random_num("route"), name="SetRoute")

        self._safe_exec(create_component.create_component,
                        self.Tenant_Pro_Id, modelname, self.Env_Id, projectname,
                        random_num.random_num("component"), Nacos_Id, application_id, name="组件导入")

        # 后端和前端一样只需要自动化绑定基线泳道
        instance_ids = self._safe_exec(get_instance_ids.get_instance_ids,
                                       application_id, modelname, self.Tenant_Pro_Id, name="组件实例ID")

        self._safe_exec(bind_base_swimlane.bind_base_swimlane,
                        self.Tenant_Pro_Id, self.Lane_Group_Id, self.Base_Lane_Id,
                        instance_ids, modelname, name="绑定基线泳道")

        '''后端不再自动克隆灰度泳道需要Ivan人工审批后手动操作绑定灰度泳道
        component_id = self._safe_exec(get_component_id.get_component_id,
                                       modelname, self.Tenant_Pro_Id, application_id, name="组件ID")

        self._safe_exec(update_component.get_component_info,
                        self.Tenant_Pro_Id, modelname, self.Env_Id, projectname,
                        random_num.random_num("release"), random_num.random_num("component"), Nacos_Id,self.Base_Lane_Id, component_id, application_id, name="更新组件")

        self._safe_exec(release_plans.get_component_info,
                        self.Tenant_Pro_Id, modelname, self.Env_Id, projectname,
                        random_num.random_num("release"), random_num.random_num("component"),
                        Nacos_Id, tenant_id,self.Base_Lane_Id, self.Gray_Lane_Id, component_id, application_id, name="发布计划")
        '''

    # === frontend 专属逻辑 ===
    def _deploy_frontend(self, config, projectname, modelname, application_id):
        """前端模块的 FAT 部署流程"""
        site = config["site"]
        pipeline_id = config["pipeline_id"]
        Nacos_Id = config["Nacos_Id"]

        self._safe_exec(fat_init.fat_init,
                        self.Digi_Base_Id, pipeline_id, projectname, modelname, "frontend", site, name="初始化")

        self._safe_exec(create_component.create_component,
                        self.Tenant_Pro_Id, modelname, self.Env_Id, projectname,
                        random_num.random_num("component"), Nacos_Id, application_id, name="组件导入")

        instance_ids = self._safe_exec(get_instance_ids.get_instance_ids,
                                       application_id, modelname, self.Tenant_Pro_Id, name="组件实例ID")

        self._safe_exec(bind_base_swimlane.bind_base_swimlane,
                        self.Tenant_Pro_Id, self.Lane_Group_Id, self.Base_Lane_Id,
                        instance_ids, modelname, name="绑定基线泳道")

    # === 配置选择 ===
    def _get_fat_config(self, modelname, modeltype):
        if modelname.startswith("c66-") and modeltype == "backend":
            return {
                "templatesid": "223b9c1f000147aab3d904c8e1e0b5fe",
                "pipelinename": modelname,
                "Nacos_Id": "ecb6a768-e8c7-425e-8bb2-0b403c4efa06",
                "site": "fat-c66",
                "tenant_id": "fat-c66",
                "pipeline_id": "303382f112a44960bb08bf16c60d0f42",
                "dns_ip": "10.131.158.195",
                "nacos_content": self._backend_nacos_config(modelname),
            }
        elif modelname.startswith("b55-") and modeltype == "backend":
            return {
                "templatesid": "c4de86020a32402a9a6ac06dfde7cf41",
                "pipelinename": modelname,
                "Nacos_Id": "3aaae8e3-a988-4517-b028-48070c8c599b",
                "site": "fat-b55",
                "tenant_id": "fat-b55",
                "pipeline_id": "f0a8d9eecea44487ad8818a6518b9c60",
                "dns_ip": "10.131.158.195",
                "nacos_content": self._backend_nacos_config(modelname),
            }
        elif modelname.startswith("c66-") and modeltype == "frontend":
            return {
                "templatesid": "0cb4a4500ee84cb994ce61b126e3e4ee",
                "pipelinename": modelname,
                "Nacos_Id": "ecb6a768-e8c7-425e-8bb2-0b403c4efa06",
                "site": "fat-frontend-c66",
                "tenant_id": "8d2404f8-1a98-44f3-901e-ef114eaa8e7c",
                "pipeline_id": "dd7d3cb544e447a79910a65d90d01d30",
                "dns_ip": "10.131.159.13",
                "nacos_content": self._frontend_nacos_config(modelname),
            }
        elif modelname.startswith("b55-") and modeltype == "frontend":
            return {
                "templatesid": "cbdce2659adf4d0a8e486c5cf6d6e22e",
                "pipelinename": modelname,
                "Nacos_Id": "3aaae8e3-a988-4517-b028-48070c8c599b",
                "site": "fat-frontend-b55",
                "tenant_id": "fat-frontend-b55",
                "pipeline_id": "4a0f916623154b4a820d6eeb9481735b",
                "dns_ip": "10.131.159.13",
                "nacos_content": self._frontend_nacos_config(modelname),
            }
        return None

    # === Nacos 配置模板 ===
    def _backend_nacos_config(self, modelname: str) -> str:
        return f"""server.port = 8080
server.model.name = {modelname} 
"""

    def _frontend_nacos_config(self, modelname: str) -> str:
        return f"""server {{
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

    # === 安全执行包装器 ===
    def _safe_exec(self, func, *args, name="", **kwargs):
        try:
            result = self._safe_call(func, *args, **kwargs)
            logger.info(f"{name} 成功: {result}")
            return result
        except Exception as e:
            logger.error(f"{name} 失败: {e}", exc_info=True)
            raise




#if __name__ == '__main__':
    #deploy_fat("middleware", "c66-test-allan","backend","gray")
#    create_nacos("backend","c66-test-allan")
