import json
import sys
import logging
import safe_request

# 日志配置
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def send_lark_notification(webhook_url, content, title, mention_all):

    headers = {
        "Content-Type": "application/json"
    }

    message_data = {
        "msg_type": "interactive",
        "card": {
            "config": {
                "wide_screen_mode": True,
                "enable_forward": True
            },
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": title
                }
            },
            "elements": [
                {
                    "tag": "div",
                    "text": {
                        "tag": "lark_md",
                        "content": content
                    }
                }
            ]
        }
    }

    # 如果 @所有人
    if mention_all:
        message_data["card"]["elements"].append({
            "tag": "note",
            "elements": [{
                "tag": "plain_text",
                "content": "@所有人"
            }]
        })
    safe_request.safe_request("post", webhook_url, headers=headers, data=json.dumps(message_data))
    logging.info("Lark 消息发送成功")
    print("Lark 消息发送成功")

'''
if __name__ == '__main__':
    WEBHOOK_URL = sys.argv[1]
    CONTENT = sys.argv[2]
    title = sys.argv[3]
    mention_all = sys.argv[4]

    send_lark_notification(WEBHOOK_URL, CONTENT, title, mention_all)
'''