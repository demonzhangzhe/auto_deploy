import sys
import logging
import time
import safe_request
import requests
from get_projectid import get_projectid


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


def run(pipelinename,version,pipelineid,env,token):
    url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/3df5d37248354ee4b97fcb96a68556a3/api/pipelines/{pipelineid}/run"
    if env == "uat":
        image_alias = "digi-fat"
    elif env == "prod":
        image_alias = "digi-uat"
    headers = {
        "X-Auth-Token": token,
        "Content-Type": "application/json;charset=UTF-8"
    }
    payload = {"sources":[
      {
        "type": "artifact",
        "params": {
          "alias": f"{image_alias}_image",
          "artifact_params": {
            "version": f"{version}",
            "path": f"swr.ap-southeast-3.myhuaweicloud.com/{image_alias}/{pipelinename}:{version}",
            "package_name": f"{pipelinename}"
          }
        }
      }
    ]}


    data=safe_request.safe_request("post", url, headers=headers, json=payload)
    if data is not None:
       print(f"FAT环境初始化流水线{pipelinename} 触发成功")
    else:
        print(f"FAT环境初始化流水线{pipelinename} 触发失败")
        sys.exit(1)
    while True:
        url = f"https://cloudpipeline-ext.ap-southeast-3.myhuaweicloud.com/v5/3df5d37248354ee4b97fcb96a68556a3/api/pipelines/{pipelineid}/pipeline-runs/detail"
        params = {}
        data = safe_request.safe_request("get", url, headers=headers, params=payload)
        name = data["name"]
        if data["status"] == "RUNNING" or data["status"] == "INIT":
            print("流水线还在运行中,请稍等 ...")
            time.sleep(5)
        elif data["status"] == "COMPLETED":
            return f"FAT环境初始化 DIGI-BASE 域下的 {name} 流水线执行完成"
            break
        else:
            tmp = data["status"]
            return f"FAT环境初始化 DIGI-BASE 域下的 {name}  流水线执行失败，原因：{tmp}"
            #print(f"Pipeline {cce_namespace} {service_name} has completed.")
            #logging.info(f"Pipeline {cce_namespace} {service_name} has completed.")
            break



def main(env,token):
        data2 = [
            # 填写镜像名称和版本号

        ]
        if env == "uat":
            pipelineid="fccc26391f2041baa9fe019c8c8de016"
        elif env == "prod":
            pipelineid="f7f7571a192e491ba20f79e13cc87424"
        for name, version in data2:
                run(name, version, pipelineid,env,token)
                #break


if __name__ == '__main__':
    main("prod",init_token())
    #projectlist = {"BP"}
    #for projectname in projectlist:
    #    projectid = get_projectid(projectname,init_token())
        #main(projectid,"UAT滚动","-aliyun",init_token())