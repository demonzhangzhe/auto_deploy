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

def create_dns(projectname,dnsname,ip,token):

  url = "https://dns.ap-southeast-3.myhuaweicloud.com/v2.1/zones/ff8080829295dba9019367b7bda5326c/recordsets"

  payload = {
      "name": f"{dnsname}.dgfat.com",
      "type": "A",
      "records": [ip]
  }

  headers = {
    'X-Auth-Token': token,
    "Content-Type": "application/json;charset=UTF-8"
  }
  data=safe_request.safe_request("post", url, headers=headers, json=payload)
  if data is not None:
    #logging.info(f"DNS record {dnsname}.dgfat.com created successfully")
    #print(f"DNS record {dnsname}.dgfat.com created successfully")
    #return f"DNS record {dnsname}.dgfat.com created successfully"
    return  f"{projectname}域的 {dnsname}.dgfat.com模块创建dns域名成功"
  else:
    logger.error(f"{projectname}域的 {dnsname}.dgfat.com模块创建dns域名失败")
    print(f"{projectname}域的 {dnsname}.dgfat.com模块创建dns域名失败")
    sys.exit(1)
    #return f"{projectname}域的 {dnsname}.dgfat.com模块创建dns域名失败"
'''
if __name__ == '__main__':
    dnsname = sys.argv[1]
    ip = sys.argv[2]
    token = sys.argv[3]
    create_dns(dnsname,ip,token)
'''
