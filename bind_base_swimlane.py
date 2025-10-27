import sys
import logging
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

def bind_base_swimlane(project_id,lane_group_id,lane_id,instance_ids,instance_name,token):
    url = f"https://servicestage.ap-southeast-3.myhuaweicloud.com/v3/{project_id}/cas/swimlane-group/{lane_group_id}/swimlane/{lane_id}/component-instances"

    headers = {
        'Content-Type': 'application/json;charset=utf8',
        'X-Auth-Token': token
    }

    payload = {"instance_ids": [instance_ids],"action": "ADD"}
    data=safe_request.safe_request("put", url, headers=headers, json=payload)
    if data is not None:
        return data
        #logging.info(f"base swimlane {instance_name} record bing successfully")
        #print(f"base swimlane {instance_name} record bing successfully")
    else:
        logger.error(f"基线泳道绑定 {instance_name} 失败")
        print(f"基线泳道绑定 {instance_name} 失败")
        sys.exit(1)
        #return f"基线泳道绑定 {instance_name} 失败"




'''
if __name__ == '__main__':
    project_id = sys.argv[1]
    lane_group_id = sys.argv[2]  # 项目ID
    lane_id = sys.argv[3]  # 泳道ID
    instance_ids = sys.argv[4]  # 实例ID列表
    instance_name = sys.argv[5]  # 应用ID
    token = sys.argv[6]  # 认证 Token
    bind_base_swimlane(project_id,lane_group_id,lane_id,instance_ids,instance_name,token)
'''

