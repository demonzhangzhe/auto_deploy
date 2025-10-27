import logging
from typing import Literal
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

    def __init__(
        self,
        projectname: str,
        modelname: str,
        env: str,
        deploymodel: str,
        modeltype: str,
        Enterprise_Project_Id = "0",
        Tenant_Pro_Id = "efa23b7b6880499abd73a26c8548d57c",
        App_Gateway_Id = "8373d914-4f47-48d3-bbfb-b629a315bc1e",
        Digi_Base_Id="c1790a80bff24ef0b2b16c0cfc450361",
        Env_Id="95a64989-7e4d-41a3-af48-fc554330a4a8",
        Lane_Group_Id = "d4597876-927e-4abd-bd32-5f3407166d2b",
        Base_Lane_Id = "a859469d-e97c-4066-bff0-89de862fa71c",
        Gray_Lane_Id = "0a883040-6ed7-414a-af7f-e6bafeb4321c",
        site = str,
        tenant_id = str,
        Nacos_Id = str,
        dns_ip = str,
        nacos_content = str,
        pipeline_id = str,
        templatesid = str,
        pipelinename = str,
        version = str,
        user= str,
        password= str,
        token: str = None

    ):
        self.projectname = projectname
        self.modelname = modelname
        self.env = env
        self.deploymodel = deploymodel
        self.modeltype = modeltype
        self.Enterprise_Project_Id = Enterprise_Project_Id
        self.Tenant_Pro_Id = Tenant_Pro_Id
        self.App_Gateway_Id = App_Gateway_Id
        self.Digi_Base_Id = Digi_Base_Id
        self.Env_Id = Env_Id
        self.Lane_Group_Id = Lane_Group_Id
        self.Base_Lane_Id = Base_Lane_Id
        self.Gray_Lane_Id = Gray_Lane_Id
        self.site = site
        self.tenant_id = tenant_id
        self.Nacos_Id = Nacos_Id
        self.dns_ip = dns_ip
        self.nacos_content = nacos_content
        self.pipeline_id = pipeline_id
        self.templatesid = templatesid
        self.pipelinename = pipelinename
        self.version = version
        self.user = user,
        self.password = password,
        self.token = token or init_token.init_token(self.user, self.password)

        if self.deploymodel == "rolling" and self.env.lower() == "uat":
            self.templatesid = "e1f9d2a18a7f4f57b7ad43762618529b"
            self.deploymodel = "滚动"
            self.pipelinename = f"UAT-{self.modelname}"
        elif self.deploymodel == "rolling" and self.env.lower() == "prod":
            self.templatesid = "c5bb33b4609746dc883968c37e8975eb"
            self.deploymodel = "滚动"
            self.pipelinename = f"PROD-{self.modelname}"
        elif self.deploymodel == "greenbule" and self.env.lower() == "uat":
            self.templatesid = "8f03dbe4a19e44debdf050d045642cc3"
            self.deploymodel = "蓝绿"
            self.pipelinename = f"UAT-{self.modelname}"
        elif self.deploymodel == "greenbule" and self.env.lower() == "prod":
            self.templatesid = "4d9884852d0d4a03b35fb294e58d2deb"
            self.deploymodel = "蓝绿"
            self.pipelinename = f"PROD-{self.modelname}"
        elif self.env.lower() == "fat" and self.modeltype.lower() == "backend":
            self.templatesid = "223b9c1f000147aab3d904c8e1e0b5fe"
            self.pipelinename = self.modelname
        elif self.env.lower() == "fat" and self.modeltype.lower() == "frontend":
            self.templatesid = "0cb4a4500ee84cb994ce61b126e3e4ee"
            self.pipelinename = self.modelname

        if self.modelname.lower().startswith("c66-") and self.modeltype.lower() == "backend":
            self.Nacos_Id = "ecb6a768-e8c7-425e-8bb2-0b403c4efa06"
            self.site = "fat-c66"
            self.tenant_id = self.site
            self.pipeline_id = "303382f112a44960bb08bf16c60d0f42"
            self.dns_ip = "10.131.158.195"
            self.nacos_content = f"""
server.port = 8080
server.model.name = {self.modelname} 
            """
        elif self.modelname.lower().startswith("b55-") and self.modeltype.lower() == "backend":
            self.Nacos_Id = "3aaae8e3-a988-4517-b028-48070c8c599b"
            self.site = "fat-b55"
            self.tenant_id = self.site
            self.pipeline_id = "690bc52cd57c45f08fab635887448dec"  # B55_backendx86_initpiple_id
            # self.pipeline_id = "7e881cea12314967b6d5dd693e2c61e7" #B55_backendarm_initpiple_id
            self.dns_ip = "10.131.158.195"
            self.nacos_content = f"""
server.port = 8080
server.model.name = {self.modelname} 
            """
        elif self.modelname.lower().startswith("c66-") and self.modeltype.lower() == "frontend":
            self.Nacos_Id = "ecb6a768-e8c7-425e-8bb2-0b403c4efa06"
            self.site = "fat-frontend-c66"
            self.dns_ip = "10.131.159.13"
            self.tenant_id = "8d2404f8-1a98-44f3-901e-ef114eaa8e7c"
            self.pipeline_id = "dd7d3cb544e447a79910a65d90d01d30"
            self.nacos_content = f"""
server {{
    listen 8080;
    server_name {self.modelname}.dgfat.com;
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
        elif self.modelname.lower().startswith("b55-") and self.modeltype.lower() == "frontend":
            self.Nacos_Id = "3aaae8e3-a988-4517-b028-48070c8c599b"
            self.site = "fat-frontend-b55"
            self.tenant_id = self.site
            self.dns_ip = "10.131.159.13"
            self.pipeline_id = "d0096589cf8f45b0b5bb3b93bb269273"  # B55_frontendx86_initpiple_id
            # self.pipeline_id = "4a0f916623154b4a820d6eeb9481735b" #B55_frontendarm_initpiple_id
            self.nacos_content = f"""
        server {{
            listen 8080;
            server_name {self.modelname}.dgfat.com;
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

        logger.info("Deployer 初始化: projectname=%s, modelname=%s, env=%s, deploymodel=%s, type=%s",
                    self.projectname, self.modelname, self.env, self.deploymodel, self.modeltype)


    def get_application_id(self):
        """
        获取应用ID
        :param projectname: 域名称
        :return: 应用ID
        """
        try:
            application_id = get_application_id.get_application_id(self.projectname,self.Tenant_Pro_Id,init_token.init_token())
            logger.info(f"获取应用ID成功: {application_id}")
            return application_id
        except Exception as e:
            logger.error(f"获取应用ID失败: {e}")
            raise


    def get_component_id(self):
        """
        获取组件ID
        :param modelname: 模块名称
        :param projectname: 域名称
        :return: 组件ID
        """
        try:
            application_id = get_application_id.get_application_id(self.projectname,self.Tenant_Pro_Id,init_token.init_token())
            component_id = get_component_id.get_component_id(self.modelname,self.Tenant_Pro_Id,application_id,init_token.init_token())
            logger.info(f"获取组件ID成功: {component_id}")
            return component_id
        except Exception as e:
            logger.error(f"获取组件ID失败: {e}")
            raise

    def get_instance_ids(self):
        """
        获取组件实例id
        :param modelname: 模块名称
        :return: 组件实例ID
        """
        try:
            instance_ids = get_instance_ids.get_instance_ids(self.application_id,self.modelname,init_token.init_token())
            logger.info(f"获取组件实例ID成功: {instance_ids}")
        except Exception as e:
            logger.error(f"获取组件实例ID失败: {e}")
            raise


    def create_dns(self):
        """
        华为云公网DNS创建公网地址解析。
        :param modelname: 模块名称
        :return: None
        """
        try:
            create_dns.create_dns(self.modelname,self.dns_ip,self.token)
            logger.info(f"{self.projectname} 域的 {self.modelname} 模块创建dns域名成功")
        except Exception as e:
            logger.error(f"{self.projectname} 域的 {self.modelname} 模块创建DNS域名失败: {e}")
            raise


    def create_nacos(self):
        """
        创建CSE微服务中心的配置中心的Nacos配置
        :param modelname: 模块名称
        :return: None
        """
        try:
            create_nacos.create_nacos(self.Tenant_Pro_Id, self.Enterprise_Project_Id, self.Nacos_Id, self.modelname, self.site, self.tenant_id, self.nacos_content,init_token.init_token())
            logger.info(f"{self.projectname} 域的 {self.modelname} 模块创建CSE微服务中心的配置中心的Nacos配置成功")
        except Exception as e:
            logger.error(f"{self.projectname} 域的 {self.modelname} 模块创建CSE微服务中心的配置中心的Nacos配置失败: {e}")
            raise


    def create_setdns(self):
        """
        创建CSE微服务中心的应用网关的域名配置
        :param modelname: 模块名称
        :return: None
        """
        try:
            create_setdns.create_setdns(self.Tenant_Pro_Id, self.App_Gateway_Id, self.Enterprise_Project_Id, self.modelname,init_token.init_token())
            logger.info(f"{self.projectname} 域的 {self.modelname} 模块创建CSE微服务中心的应用网关的域名配置成功")
        except Exception as e:
            logger.error(f"{self.projectname} 域的 {self.modelname} 模块创建CSE微服务中心的应用网关的域名配置失败: {e}")
            raise


    def digi_base_init(self):
        """
        digi-base流水线模块初始化
        :param modelname: 模块名称
        :param modeltype: 模块类型
        :param projectname: 域名称
        :return: None
        """
        try:
            fat_init.fat_init(self.Digi_Base_Id, self.pipeline_id, self.projectname, self.modelname, self.modeltype, self.site,init_token.init_token())
            logger.info(f"{self.projectname} 域的 {self.modelname} 模块digi-base流水线模块初始化成功")
        except Exception as e:
            logger.error(f"{self.projectname} 域的 {self.modelname} 模块digi-base流水线模块初始化失败: {e}")
            raise




    def create_setsvc(self):
        """
        创建CSE微服务中心的应用网关的服务管理
        :param modelname: 模块名称
        :return: None
        """
        try:
            create_setsvc.create_setsvc(self.Tenant_Pro_Id, self.App_Gateway_Id, self.Enterprise_Project_Id, self.site, self.modelname, init_token.init_token())
            logger.info(f"{self.projectname} 域的 {self.modelname} 模块创建CSE微服务中心的应用网关的服务管理成功")
        except Exception as e:
            logger.error(f"{self.projectname} 域的 {self.modelname} 模块创建CSE微服务中心的应用网关的服务管理失败: {e}")
            raise


    def create_setroute(self):
        """"
        创建CSE微服务中心的应用网关的路由管理
        :param modelname: 模块名称
        :return: None
        """
        try:
            create_setroute.create_setroute(self.Tenant_Pro_Id, self.App_Gateway_Id, self.Enterprise_Project_Id, self.modelname,self.site, random_num.random_num("route"),init_token.init_token())
            logger.info(f"{self.projectname} 域的 {self.modelname} 模块创建CSE微服务中心的应用网关的路由管理成功")
        except Exception as e:
            logger.error(f"{self.projectname} 域的 {self.modelname} 模块创建CSE微服务中心的应用网关的路由管理失败: {e}")
            raise


    def import_component(self):
        """
        在应用管理和运维平台中导入组件,前端模块需要
        调用 get_application_id 获取 application_id ,再通过 modelname 和 modeltype 筛选出 Nacos_Id 和调用 random_num 下的 random_num("component") 随机生成组件版本号.
        再通过 Tenant_Pro_Id,modelname, Env_Id,projectname, random_num.random_num("component"),Nacos_Id, application_id,为入参.调用 create_component 在应用管理和运维平台中导入组件
        :param modelname: 模块名称
        :param projectname: 域名称
        :return: None
        """
        try:
            application_id = get_application_id.get_application_id(self.projectname,self.Tenant_Pro_Id,init_token.init_token())
            create_component.create_component(self.Tenant_Pro_Id, self.modelname, self.Env_Id, self.projectname, random_num.random_num("component"), self.Nacos_Id, application_id,init_token.init_token())
            logger.info(f"{self.projectname} 域的 {self.modelname} 模块在应用管理和运维平台中导入组件成功")
        except Exception as e:
            logger.error(f"{self.projectname} 域的 {self.modelname} 模块在应用管理和运维平台中导入组件失败: {e}")
            raise


    def bind_base_swimlane(self):
        """
        在应用管理和运维平台中将组件绑定基线泳道,前端模块导入组件后执行
        :param modelname: 模型名称
        :param projectname: 域名称
        :return: None
        """
        try:
            application_id = get_application_id.get_application_id(self.projectname,self.Tenant_Pro_Id,init_token.init_token())
            bind_base_swimlane.get_instance_ids(application_id, self.Enterprise_Project_Id, self.Lane_Group_Id, self.Base_Lane_Id,self.modelname, self.projectname, self.Tenant_Pro_Id,init_token.init_token())
            logger.info(f"{self.projectname} 域的 {self.modelname} 模块在应用管理和运维平台中绑定基线泳道成功")
        except Exception as e:
            logger.error(f"{self.projectname} 域的 {self.modelname} 模块在应用管理和运维平台中绑定基线泳道失败: {e}")
            raise


    def update_component(self):
        """
        在应用管理和运维平台中更新已经导入的组件，为了绑定Sermant Injector插件并绑定基线泳道,后端模块需要
        通过projectname和Tenant_Pro_Id 作为入参参数调用 get_application_id 模块,查询出 application_id.再用Tenant_Pro_Id, modelname, Env_Id, projectname,random_num.random_num("component"), Nacos_Id, application_id调用
        :param modelname: 模块名称
        :param projectname: 域名称
        :return: None
        """
        try:
            application_id = get_application_id.get_application_id(self.projectname, self.Tenant_Pro_Id,init_token.init_token())
            component_id = get_component_id.get_component_id(self.modelname,self.Tenant_Pro_Id,application_id,init_token.init_token())
            update_component.get_component_info(self.Tenant_Pro_Id,self.modelname, self.Env_Id, self.projectname, random_num.random_num("release"), random_num.random_num("component"),self.Nacos_Id, self.Base_Lane_Id,component_id, application_id,init_token.init_token())
            logger.info(f"{self.projectname} 域的 {self.modelname} 模块在应用管理和运维平台中升级组件成功")
        except Exception as e:
            logger.error(f"{self.projectname} 域的 {self.modelname} 模块在应用管理和运维平台中升级组件失败: {e}")
            raise


    def release_plans(self):
        """
        在应用管理和运维平台中创建发布单并执行.克隆基线泳道到灰度泳道，后端模块更新组件后需要
        :param modelname: 模块名称
        :param projectname: 域名称
        :return: None
        """
        try:
            application_id = get_application_id.get_application_id(self.projectname,self.Tenant_Pro_Id,init_token.init_token())
            component_id = get_component_id.get_component_id(self.modelname,self.Tenant_Pro_Id,application_id,init_token.init_token())
            release_plans.get_component_info(self.Tenant_Pro_Id, self.modelname, self.Env_Id, self.projectname, random_num.random_num("release"), random_num.random_num("component"),self.Nacos_Id,self.Base_Lane_Id, self.Gray_Lane_Id,component_id,application_id,init_token.init_token())
            logger.info(f"{self.projectname} 域的 {self.modelname} 模块基于base泳道克隆灰度泳道成功")
        except Exception as e:
            logger.error(f"{self.projectname} 域的 {self.modelname} 模块基于base泳道克隆灰度泳道失败: {e}")
            raise


    def deploy_fat_backend(self):
        """
        全流程部署后端新模块到FAT环境
        :param projectname: 域名称
        :param modelname: 模块名称
        :return None:
        """
        try:
            application_id = get_application_id.get_application_id(self.projectname,self.Tenant_Pro_Id,init_token.init_token())
            create_dns.create_dns(self.modelname, self.dns_ip,init_token.init_token())
            create_nacos.create_nacos(self.Tenant_Pro_Id, self.Enterprise_Project_Id, self.Nacos_Id, self.modelname, self.site, self.tenant_id, self.nacos_content,init_token.init_token())
            create_setdns.create_setdns(self.Tenant_Pro_Id, self.App_Gateway_Id, self.Enterprise_Project_Id, self.modelname,init_token.init_token())
            fat_init.fat_init(self.Digi_Base_Id, self.pipeline_id, self.projectname, self.modelname, "backend", self.site,init_token.init_token())
            create_setsvc.create_setsvc(self.Tenant_Pro_Id, self.App_Gateway_Id, self.Enterprise_Project_Id, self.site, self.modelname, init_token.init_token())
            create_setroute.create_setroute(self.Tenant_Pro_Id, self.App_Gateway_Id, self.Enterprise_Project_Id, self.modelname,self.site, random_num.random_num("route"),init_token.init_token())
            create_component.create_component(self.Tenant_Pro_Id, self.modelname, self.Env_Id, self.projectname, random_num.random_num("component"), self.Nacos_Id, application_id,init_token.init_token())
            component_id = get_component_id.get_component_id(self.modelname, self.Tenant_Pro_Id, application_id,init_token.init_token())
            update_component.get_component_info(self.Tenant_Pro_Id, self.modelname, self.Env_Id, self.projectname, random_num.random_num("release"), random_num.random_num("component"), self.Nacos_Id,self.Base_Lane_Id, component_id, application_id,init_token.init_token())
            release_plans.get_component_info(self.Tenant_Pro_Id, self.modelname, self.Env_Id, self.projectname, random_num.random_num("release"),random_num.random_num("component"), self.Nacos_Id, self.Base_Lane_Id, self.Gray_Lane_Id,component_id, application_id,init_token.init_token())
            projectid = get_projectid.get_projectid(self.projectname,init_token.init_token())
            groupid = get_groupid.get_groupid(projectid, "fat", "gray",  init_token.init_token())
            pipelineid = createpipeline.createpipeline(self.pipelinename, projectid, self.templatesid, "fat",  init_token.init_token())
            swich_group.swich_group(projectid, groupid, pipelineid, self.pipelinename, self.projectname,  init_token.init_token())
            logger.info(f"部署fat环境 {self.projectname} 域的 {self.modelname} 的后端模块成功")
        except Exception as e:
            logger.error(f"部署fat环境 {self.projectname} 域的 {self.modelname} 的后端模块失败: {e}")
            raise


    def deploy_fat_frontend(self):
        """
        全流程部署前端新模块到FAT环境
        :param projectname: 域名称
        :param modelname: 模块名称
        :return None:
        """
        try:
            application_id = get_application_id.get_application_id(self.projectname,self.Tenant_Pro_Id,init_token.init_token())
            create_dns.create_dns(self.modelname, self.dns_ip, init_token.init_token())
            create_nacos.create_nacos(self.Tenant_Pro_Id, self.Enterprise_Project_Id, self.Nacos_Id, self.modelname, self.site, self.tenant_id, self.nacos_content,init_token.init_token())
            fat_init.fat_init(self.Digi_Base_Id, self.pipeline_id, self.projectname, self.modelname, "frontend", self.site,init_token.init_token())
            create_component.create_component(self.Tenant_Pro_Id, self.modelname, self.Env_Id, self.projectname,random_num.random_num("component"), self.Nacos_Id, application_id, init_token.init_token())
            instance_ids = get_instance_ids.get_instance_ids(application_id,self.Enterprise_Project_Id,self.Lane_Group_Id,self.Base_Lane_Id,self.modelname,self.projectname, self.Tenant_Pro_Id,init_token.init_token())
            bind_base_swimlane.bind_base_swimlane(self.Tenant_Pro_Id,self.Lane_Group_Id,self.Base_Lane_Id,instance_ids,self.modelname, init_token.init_token())
            projectid = get_projectid.get_projectid(self.projectname,init_token.init_token())
            groupid = get_groupid.get_groupid(projectid, "fat", "gray",  init_token.init_token())
            pipelineid = createpipeline.createpipeline(self.pipelinename, projectid, self.templatesid, "fat",  init_token.init_token())
            swich_group.swich_group(projectid, groupid, pipelineid, self.pipelinename, self.projectname,  init_token.init_token())
            logger.info(f"部署fat环境 {self.projectname} 域的 {self.modelname} 的前端模块成功")
        except Exception as e:
            logger.error(f"部署fat环境 {self.projectname} 域的 {self.modelname} 的前端模块失败: {e}")
            raise


    def create_pipeline(self):
        """
        创建新模块部署流水线
        :param projectname: 域名称
        :param env: 部署环境
        :param deploymodel 部署流水线部署方式(rolling,greenbule,gray)
        :return: None
        """
        try:
            projectid = get_projectid.get_projectid(self.projectname, init_token.init_token())
            groupid = get_groupid.get_groupid(projectid, self.env, self.deploymodel, init_token.init_token())
            pipelineid = createpipeline.createpipeline(self.pipelinename, projectid, self.templatesid, self.env,init_token.init_token())
            swich_group.swich_group(projectid, groupid, pipelineid, self.pipelinename, self.projectname, init_token.init_token())
            logger.info(f"创建 {self.env} 环境的 {self.projectname} 域的流水线成功")
        except Exception as e:
            logger.error(f"创建 {self.env} 环境的 {self.projectname} 域的流水线失败: {e}")
            raise


    def init_service(self):
        """
        执行init_service初始化流水线在K8S上创建svc
        :param projectname: 域名称
        :param modelname: 模块名称
        :param env: 部署环境
        :return: None
        """
        try:
            projectid = get_projectid.get_projectid(self.projectname, init_token.init_token())
            pipelineid = get_pipelineid.get_pipelineid(self.projectname,projectid,"service-init",init_token.init_token())
            stages_job = get_stage_job.get_stage_job(self.projectname,self.modelname,projectid,pipelineid,self.env,init_token.init_token())
            stage = stages_job["choose_stages"]
            job = stages_job["choose_jobs"]
            init_service.init_service(pipelineid,self.projectname, projectid, self.modelname, self.env, stage,job,init_token.init_token())
            logger.info(f"初始化service {self.env} 的 {self.projectname} 域的 {self.modelname} 模块成功")
        except Exception as e:
            logger.error(f"初始化service {self.env} 的 {self.projectname} 域的 {self.modelname} 模块失败: {e}")
            raise


    def run_pipeline(self):
        """
        运行部署流水线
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

        projectid = get_projectid.get_projectid(self.projectname, init_token.init_token())
        pipelineid = get_pipelineid.get_pipelineid(self.projectname, projectid,self.pipelinename, init_token.init_token())
        run_pipeline.run_pipeline(projectid, pipelineid,self.modelname,self.version,alias,self.pipelinename,init_token.init_token())

    def init_uat_prod(self):
        """
        初始化uat和生产环境，根据流水线模版创建流水线,然后执行init_service初始化svc
        :param projectname: 域名称
        :param env: 部署环境
        :param deploymodel: 部署方式
        :param modelname: 新模块名称
        :return: None
        """
        try:
            projectid = get_projectid.get_projectid(self.projectname,init_token.init_token())
            groupid = get_groupid.get_groupid(projectid, self.env, self.deploymodel,  init_token.init_token())
            pipelineid = createpipeline.createpipeline(self.pipelinename, projectid, self.templatesid, self.env,  init_token.init_token())
            swich_group.swich_group(projectid, groupid, pipelineid, self.pipelinename, self.projectname,  init_token.init_token())
            pipelineid = get_pipelineid.get_pipelineid(self.projectname,projectid,"service-init",init_token.init_token())
            stages_job = get_stage_job.get_stage_job(self.projectname,self.modelname,projectid,pipelineid,self.env,init_token.init_token())
            stage = stages_job["choose_stages"]
            job = stages_job["choose_jobs"]
            init_service.init_service(pipelineid,self.projectname, projectid, self.modelname, self.env, stage,job,init_token.init_token())
            logger.info(f"{self.env} 环境的 {self.projectname} 域的 {self.modelname} 模块创建流水线和初始化成功")
        except Exception as e:
            logger.error(f"{self.env} 环境的 {self.projectname} 域的 {self.modelname} 模块创建流水线和初始化失败: {e}")
            raise

    def deploy_fat(self):
        """
        全流程部署fat环境
        :param projectname: 域名称
        :param env: 部署环境
        :param deploymodel: 部署方式
        :param modelname: 新模块名称
        :param modeltype: 模块端类型
        :return: None
        """
        try:
            if self.env.lower() == "uat":
                self.pipelinename = f"UAT-{self.modelname}"
            elif self.env.lower() == "prod":
                self.pipelinename = f"PROD-{self.modelname}"
            else:
                self.pipelinename = self.modelname
            application_id = get_application_id.get_application_id(self.projectname,self.Tenant_Pro_Id,init_token.init_token())
            create_dns.create_dns(self.modelname, self.dns_ip,init_token.init_token())
            create_nacos.create_nacos(self.Tenant_Pro_Id, self.Enterprise_Project_Id, self.Nacos_Id, self.modelname, self.site, self.tenant_id, self.nacos_content,init_token.init_token())
            if self.modeltype.lower() == "backend":
                create_setdns.create_setdns(self.Tenant_Pro_Id, self.App_Gateway_Id, self.Enterprise_Project_Id, self.modelname,init_token.init_token())
                fat_init.fat_init(self.Digi_Base_Id, self.pipeline_id, self.projectname, self.modelname, self.modeltype, self.site,init_token.init_token())
                create_setsvc.create_setsvc(self.Tenant_Pro_Id, self.App_Gateway_Id, self.Enterprise_Project_Id, self.site, self.modelname, init_token.init_token())
                create_setroute.create_setroute(self.Tenant_Pro_Id, self.App_Gateway_Id, self.Enterprise_Project_Id, self.modelname,self.site, random_num.random_num("route"),init_token.init_token())
                create_component.create_component(self.Tenant_Pro_Id, self.modelname, self.Env_Id, self.projectname, random_num.random_num("component"), self.Nacos_Id, application_id,init_token.init_token())
                component_id = get_component_id.get_component_id(self.modelname, self.Tenant_Pro_Id, application_id,init_token.init_token())
                update_component.get_component_info(self.Tenant_Pro_Id, self.modelname, self.Env_Id, self.projectname, random_num.random_num("release"), random_num.random_num("component"), self.Nacos_Id,self.Base_Lane_Id, component_id, application_id,init_token.init_token())
                release_plans.get_component_info(self.Tenant_Pro_Id, self.modelname, self.Env_Id, self.projectname, random_num.random_num("release"),random_num.random_num("component"), self.Nacos_Id, self.Base_Lane_Id, self.Gray_Lane_Id,component_id, application_id,init_token.init_token())
            elif self.modeltype.lower() == "frontend":
                fat_init.fat_init(self.Digi_Base_Id, self.pipeline_id, self.projectname, self.modelname, self.modeltype,self.site, init_token.init_token())
                create_component.create_component(self.Tenant_Pro_Id, self.modelname, self.Env_Id, self.projectname,random_num.random_num("component"), self.Nacos_Id, application_id,init_token.init_token())
                instance_ids = get_instance_ids.get_instance_ids(application_id, self.Enterprise_Project_Id,self.Lane_Group_Id, self.Base_Lane_Id, self.modelname,self.projectname, self.Tenant_Pro_Id,init_token.init_token())
                bind_base_swimlane.bind_base_swimlane(self.Tenant_Pro_Id, self.Lane_Group_Id, self.Base_Lane_Id,instance_ids, self.modelname, init_token.init_token())
            projectid = get_projectid.get_projectid(self.projectname,init_token.init_token())
            groupid = get_groupid.get_groupid(projectid, self.env, self.deploymodel,  init_token.init_token())
            pipelineid = createpipeline.createpipeline(self.pipelinename, projectid, self.templatesid, self.env ,init_token.init_token())
            swich_group.swich_group(projectid, groupid, pipelineid, self.pipelinename, self.projectname,  init_token.init_token())
            logger.info(f"部署 {self.env} 环境的 {self.modelname} 模块成功")
        except Exception as e:
            logger.error(f"部署 {self.env} 环境的 {self.modelname} 模块失败: {e}")
            raise