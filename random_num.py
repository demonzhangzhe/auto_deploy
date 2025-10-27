import sys
import logging
import requests
import safe_request
import random
import string

logging.basicConfig(
    filename='mylog.log',      # 输出到文件
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)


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