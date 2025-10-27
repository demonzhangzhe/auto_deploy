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



def pipeline_tag(pipelinename,short_name,tag_name,project_id,pipelineList,tagList,token):

  url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipeline-tag/set-tags"

  payload = {
    "pipelineList": [f"{pipelineList}"],
    "tagList": tagList
  }

  headers = {
    'X-Auth-Token': token,
    "Content-Type": "application/json;charset=UTF-8"
  }

  data=safe_request.safe_request("post", url, headers=headers, json=payload)
  if data is not None:
    logging.info(f"pipeline {pipelinename} tag {tag_name} and {short_name} bind successfully")
    print(f"pipeline {pipelinename} tag {tag_name} and {short_name} bind successfully")
  else:
    logger.error(f"pipeline {pipelinename} tag {tag_name} and {short_name} bind filed")
    print(f"pipeline {pipelinename} tag {tag_name} and {short_name} bind filed")
    sys.exit(1)

def get_tagid(pipelinename,project_id,pipeline_id,token):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipeline-tag/list"

    headers = {
        'X-Auth-Token': token,
        "Content-Type": "application/json;charset=UTF-8"
    }
    prefix_to_tag = {
        "149-GLI-": "149-GLI",
        "c66-": "FAT",
        "UAT-GREENBLUE-": "UAT",
        "PROD-GREENBLUE-": "PROD",
        # "b55-bx-": "FAT-B55",
        # "PROD-BZ-b55-bx-": "PROD-BZ",
        "b55-": "FAT-B55",
        "PROD-BZ-": "PROD-BZ",
        "PROD-": "PROD",
        "UAT-": "UAT"
    }
    '''
    prefix_to_tag  = {
        "PROD-c66-": "PROD",
        "UAT-c66-": "UAT",
        "149-GLI-c66-": "149-GLI",
        "c66-": "FAT",
        "UAT-GREENBLUE-c66-": "UAT",
        "PROD-GREENBLUE-c66-": "PROD",
        #"b55-bx-": "FAT-B55",
        #"PROD-BZ-b55-bx-": "PROD-BZ",
        "b55-": "FAT-B55",
        "PROD-BZ-b55-": "PROD-BZ"
    }
    '''
    payload = {}
    data=safe_request.safe_request("get", url, headers=headers, json=payload)
    if data is not None:
        for prefix, tag_name in prefix_to_tag.items():
            if pipelinename.startswith(prefix):
                # 去掉前缀，保留后面的部分
                if prefix == "c66-" or prefix == "b55-":
                    short_name = pipelinename
                else:
                    short_name = pipelinename[len(prefix):]

                # 收集两种匹配到的 ID：
                # 1) item.name == short_name -> 取 item.tag_id
                # 2) item.tag_name == short_name -> 取 item.id
                collected_ids = []
                for item in data:
                    if item.get("project_id") != project_id:
                        continue

                    # 情况1：name 命中，收集 tag_id
                    if item.get("name") == short_name:
                        tid = item.get("tag_id")
                        if tid:
                            collected_ids.append(tid)

                    # 情况2：tag_name 命中，收集 id
                    # 注意：有些数据里键名可能是 'tag_name'（无空格）
                    if item.get("name") == tag_name:
                        iid = item.get("tag_id")
                        if iid:
                            collected_ids.append(iid)

                # 去重（保持顺序）
                collected_ids = list(dict.fromkeys(collected_ids))

                # 这里把数组传给 pipeline_tag（原来第5个参数是单个 tag_id，现在是 list）
                pipeline_tag(pipelinename, short_name,tag_name, project_id, pipeline_id, collected_ids, token)
                break
    else:
        logger.error("get tag id failed")
        print("get tag id failed")


def create_tag(project_id,short_name,name,pipeline_id,token):
  url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipeline-tag/create"
  headers = {
    'X-Auth-Token': token,
    "Content-Type": "application/json;charset=UTF-8"
  }

  payload = {
    "name": f"{short_name}",
    "color": "#0b81f6"
  }
  #data=safe_request.safe_request("post", url, headers=headers, json=payload)
  response = requests.request("POST", url, headers=headers, json=payload)
  response.raise_for_status()
  data = response.json()
  if data is not None:
    #logging.info(f"pipeline tag  created successfully")
    print(f"{short_name} pipeline tag  created successfully")
    get_tagid(name,project_id,pipeline_id,token)

  else:
    #logger.error(f"pipeline tag created filed")
    print(f"{short_name} pipeline tag created filed")
    get_tagid(name,project_id, pipeline_id, token)

def get_pipelineid(project_id,token):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/{project_id}/api/pipelines/list"

    headers = {
        'X-Auth-Token': token,
        "Content-Type": "application/json;charset=UTF-8"
    }
    payload = {"project_ids":[f"{project_id}"],"limit":"1000"}
    prefixes = [
        "PROD-BZ-",
        "UAT-GREENBLUE-",
        "PROD-GREENBLUE-",
        "149-GLI-c66-",
        "UAT-",
        "PROD-"
    ]
    '''
    prefixes = [
        "PROD-c66-",
        "c66-",
        "UAT-c66-",
        "UAT-GREENBLUE-c66-",
        "PROD-GREENBLUE-c66-",
        "149-GLI-c66-",
        #"b55-bx-",
        #"PROD-BZ-b55-bx-"
        "b55-",
        "PROD-BZ-b55-"
    ]
    '''
    data=safe_request.safe_request("post", url, headers=headers, json=payload)
    if data is not None:
        logging.info(f"pipeline  pipelineid get successfully")
        results = []
        for pipeline in data.get("pipelines", []):
            name = pipeline.get("name", "")
            pipeline_id = pipeline.get("pipeline_id")
            banned = pipeline.get("banned")
            for prefix in prefixes:
                if name.strip().startswith(prefix) and banned==False and not name.strip().endswith("-test") and not name.strip().endswith("-aliyun"):
                    # 去掉前缀，保留后面的部分
                    short_name = name[len(prefix):]
                    create_tag(project_id,short_name,name,pipeline_id,token)
                    break  # 一个前缀匹配就够了
                elif (name.strip().startswith("c66-") or name.strip().startswith("b55-")) and banned==False and not name.strip().endswith("-test") and not name.strip().endswith("-aliyun"):
                    short_name = name
                    create_tag(project_id, short_name, name, pipeline_id, token)
                    break

    else:
        logger.error(f"pipeline pipelineid  get filed")
        print(f"pipeline pipelineid get filed")
        sys.exit(1)





if __name__ == '__main__':
    projectlist = {"UPG","DASHFLIX","COMMUNITY","AL","AS","CG","FG","Social","LDD","RISK","PAYMENT","BX","GAME","MIDDLEWARE","FOUNDATION","MARKETING","BIGDATA","SP","GM","TP","OPERATION","USER","GP","PG","AP","BP","DATA"}
    projectlist = {"BP"}
    for projectname in projectlist:
        projectid = get_projectid(projectname,init_token())
        get_pipelineid(projectid,init_token())





