from fastapi import FastAPI, HTTPException,Header,Depends
from pydantic import BaseModel
import logging
from typing import List, Dict, Optional
import main
from decrypt_aes import decrypt_aes
from core1 import Deployer
import os


encrypted_user = os.getenv("user")
encrypted_password = os.getenv("password")

if not encrypted_user or not encrypted_password:
    raise RuntimeError("未设置加密的 user/password 环境变量")

try:
    EXPECTED_user = decrypt_aes(encrypted_user, os.getenv("AES_KEY"), os.getenv("AES_IV"))
    EXPECTED_password = decrypt_aes(encrypted_password, os.getenv("AES_KEY"), os.getenv("AES_IV"))
except Exception as e:
    raise RuntimeError(f"凭证解密失败: {e}")

# 关闭 uvicorn.access 里 readinessProbe 的日志
class HealthLogFilter(logging.Filter):
    def filter(self, record):
        # 只屏蔽 /api/v1/services/health 访问日志
        return "/api/v1/services/health" not in record.getMessage()

# 获取 Uvicorn 访问日志记录器
uvicorn_access_logger = logging.getLogger("uvicorn.access")
uvicorn_access_logger.addFilter(HealthLogFilter())

app = FastAPI()
assigner = Deployer(EXPECTED_user,EXPECTED_password)

EXPECTED_TOKEN = os.getenv("API_TOKEN")
if not EXPECTED_TOKEN:
    raise RuntimeError("环境变量 API_TOKEN 未设置")

def verify_token(authorization: Optional[str] = Header(None)):
    if authorization != f"Bearer {EXPECTED_TOKEN}":
        raise HTTPException(status_code=401, detail="无效或缺失的 Authorization 头")

# 日志配置
logging.basicConfig(filename='api.log', level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class PRONAME(BaseModel):
    projectname: str

class PROMODENAME(BaseModel):
    projectname: str
    modelname: str

class GROUPID(BaseModel):
    projectname: str
    env: str
    deploymodel: str

class INITSVC(BaseModel):
    projectname: str
    env: str
    modelname: str

class DNS(BaseModel):
    modeltype: str
    modelname: str
    projectname: str

class NACOS(BaseModel):
    modeltype: str
    modelname: str

class SETDNS(BaseModel):
    modelname: str

class PIPELINEID(BaseModel):
    projectname: str
    modelname: str
    #env: str
    deploymodel: str
    modeltype: str

class DeployRequest(BaseModel):
    projectname: str
    modelname: str
    env: str
    deploymodel: str
    modeltype: str
    version: str

class RUNPIPELINE(BaseModel):
    env: str
    modelname: str
    projectname: str
    pipelinename: str
    version: str

@app.get("/api/v1/services/health")
def readiness_probe():
    """
    容器探针
    :return:
    """
    try:
        if not assigner or not EXPECTED_TOKEN:
            raise Exception("服务尚未初始化")
        return {"status": "ready"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/get_application_id", dependencies=[Depends(verify_token)])
def get_application_id(req: PRONAME):
    """
    获取项目ID
    :param req:
    :return:
    """
    try:
        result = assigner.get_application_id(
            projectname=req.projectname.lower())
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/get_component_id", dependencies=[Depends(verify_token)])
def get_component_id(req: PROMODENAME):
    """
    获取组件ID
    :param req:
    :return:
    """
    try:
        result = assigner.get_component_id(
            projectname=req.projectname.lower(),
            modelname=req.modelname
        )
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/get_projectid", dependencies=[Depends(verify_token)])
def get_projectid(req: PRONAME):
    """
    获取项目ID
    :param req:
    :return:
    """
    try:
        result = assigner.get_projectid(
            projectname=req.projectname.lower()
        )
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/get_groupid", dependencies=[Depends(verify_token)])
def get_groupid(req: GROUPID):
    """
    获取流水线组ID
    :param req:
    :return:
    """
    try:
        result = assigner.get_groupid(
            projectname=req.projectname.lower(),
            env=req.env,
            deploymodel=req.deploymodel
        )
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/get_instance_ids", dependencies=[Depends(verify_token)])
def get_instance_ids(req: PROMODENAME):
    """
    获取组件实例ID
    :param req:
    :return:
    """
    try:
        result = assigner.get_instance_ids(
            projectname=req.projectname.lower(),
            modelname=req.modelname
        )
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/get_pipelineid", dependencies=[Depends(verify_token)])
def get_pipelineid(req: PIPELINEID):
    """
    获取流水线ID
    :param req:
    :return:
    """
    try:
        result = assigner.get_pipelineid(
            deploymodel=req.projectname.lower(),
            env=req.env.lower(),
            modeltype=req.modeltype.lower(),
            projectname=req.projectname.lower(),
            modelname=req.modelname
        )
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/get_stage_job", dependencies=[Depends(verify_token)])
def get_stage_job(req: PIPELINEID):
    """
    获取流水线ID
    :param req:
    :return:
    """
    try:
        result = assigner.get_stage_job(
            deploymodel=req.projectname.lower(),
            env=req.env.lower(),
            modeltype=req.modeltype.lower(),
            projectname=req.projectname.lower(),
            modelname=req.modelname
        )
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/create_dns", dependencies=[Depends(verify_token)])
def create_dns(req: DNS):
    """
    华为云公网DNS创建公网地址解析.
    :param req:
    :return:
    """
    try:
        result = assigner.create_dns(
            modeltype=req.modeltype.lower(),
            modelname=req.modelname,
            projectname=req.projectname.lower())
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/create_nacos", dependencies=[Depends(verify_token)])
def create_nacos(req: NACOS):
    """
    创建CSE微服务中心的配置中心的Nacos配置
    :param req:
    :return:
    """
    try:
        result = assigner.create_nacos(
            modeltype=req.modeltype.lower(),
            modelname=req.modelname)
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/create_setdns", dependencies=[Depends(verify_token)])
def create_setdns(req: SETDNS):
    """
    创建CSE微服务中心的应用网关的域名配置
    :param req:
    :return:
    """
    try:
        result = assigner.create_setdns(
            modelname=req.modelname)
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/digi_base_init", dependencies=[Depends(verify_token)])
def digi_base_init(req: DNS):
    """
    digi-base流水线模块初始化
    :param req:
    :return:
    """
    try:
        result = assigner.digi_base_init(
            modeltype=req.modeltype.lower(),
            modelname=req.modelname,
            projectname=req.projectname.lower())
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/create_setsvc", dependencies=[Depends(verify_token)])
def create_setsvc(req: NACOS):
    """
    创建CSE微服务中心的应用网关的服务管理
    :param req:
    :return:
    """
    try:
        result = assigner.create_setsvc(
            modeltype=req.modeltype.lower(),
            modelname=req.modelname)
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/create_setroute", dependencies=[Depends(verify_token)])
def create_setroute(req: NACOS):
    """
    创建CSE微服务中心的应用网关的路由管理
    :param req:
    :return:
    """
    try:
        result = assigner.create_setroute(
            modeltype=req.modeltype.lower(),
            modelname=req.modelname)
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/import_component", dependencies=[Depends(verify_token)])
def import_component(req: DNS):
    """
    在应用管理和运维平台中导入组件,前端模块需要
    :param req:
    :return:
    """
    try:
        result = assigner.import_component(
            projectname=req.projectname.lower(),
            modelname=req.modelname,
            modeltype=req.modeltype.lower())
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/update_component", dependencies=[Depends(verify_token)])
def update_component(req: DNS):
    """
    在应用管理和运维平台中更新已经导入的组件，为了绑定Sermant Injector插件并绑定基线泳道,后端模块需要
    :param req:
    :return:
    """
    try:
        result = assigner.update_component(
            projectname=req.projectname.lower(),
            modelname=req.modelname,
            modeltype=req.modeltype.lower())
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/bind_base_swimlane", dependencies=[Depends(verify_token)])
def bind_base_swimlane(req: PROMODENAME):
    """
    在应用管理和运维平台中将组件绑定基线泳道,前端模块导入组件后执行
    :param req:
    :return:
    """
    try:
        result = assigner.bind_base_swimlane(
            projectname=req.projectname.lower(),
            modelname=req.modelname)
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/release_plans", dependencies=[Depends(verify_token)])
def release_plans(req: DNS):
    """
    在应用管理和运维平台中创建发布单并执行.克隆基线泳道到灰度泳道，后端模块更新组件后需要
    :param req:
    :return:
    """
    try:
        result = assigner.release_plans(
            projectname=req.projectname.lower(),
            modelname=req.modelname,
            modeltype=req.modeltype.lower())
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/init_service", dependencies=[Depends(verify_token)])
def init_service(req: INITSVC):
    """
    执行init_service初始化流水线在K8S上创建svc
    :param req:
    :return:
    """
    try:
        result = assigner.init_service(
            env=req.env.lower(),
            modelname=req.modelname,
            projectname=req.projectname.lower()
        )
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/create_pipeline", dependencies=[Depends(verify_token)])
def create_pipeline(req: PIPELINEID):
    """
    创建新模块部署流水线
    :param req:
    :return:
    """
    try:
        result = assigner.create_pipeline(
            env=req.env.lower(),
            modelname=req.modelname,
            projectname=req.projectname.lower(),
            deploymodel=req.deploymodel.lower(),
            modeltype=req.modeltype.lower()
        )
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/run_pipeline", dependencies=[Depends(verify_token)])
def run_pipeline(req: RUNPIPELINE):
    """
    运行部署流水线
    :param req:
    :return:
    """
    try:
        result = assigner.run_pipeline(
            env=req.env.lower(),
            modelname=req.modelname,
            projectname=req.projectname.lower(),
            pipelinename=req.pipelinename,
            version=req.version
        )
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/deploy_fat", dependencies=[Depends(verify_token)])
def deploy_fat(req: PIPELINEID):
    """
    全流程部署后端新模块到FAT环境
    :param req:
    :return:
    """
    try:
        #assigner.refresh_token()
        result = assigner.deploy_fat(
            modelname=req.modelname,
            projectname=req.projectname,
            deploymodel=req.deploymodel,
            modeltype=req.modeltype
        )
        return {"code": 200, "message": "OK", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
'''
@app.post("/api/v1/deploy",dependencies=[Depends(verify_token)])
def deploy_service(req: DeployRequest):
    try:
        result = main.run_deploy(
            projectname=req.projectname,
            modelname=req.modelname,
            env=req.env,
            deploymodel=req.deploymodel,
            modeltype=req.modeltype,
            user=EXPECTED_user,
            password=EXPECTED_password

        )
        return {"status": "success", "message": result}
    except Exception as e:
        logging.exception("API执行部署失败")
        raise HTTPException(status_code=500, detail=f"部署失败: {str(e)}")
'''