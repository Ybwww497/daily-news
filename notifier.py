import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

def get_access_token():
    """获取企业微信应用 Access Token"""
    corp_id = os.getenv("CORP_ID")
    corp_secret = os.getenv("CORP_SECRET")
    if not corp_id or not corp_secret:
        return None
    
    url = f"https://qyapi.weixin.qq.com/cgi-bin/gettoken?corpid={corp_id}&corpsecret={corp_secret}"
    res = requests.get(url).json()
    return res.get("access_token")

def send_by_app(content):
    """通过企业微信自建应用发送消息"""
    token = get_access_token()
    if not token:
        print("未配置应用参数，跳过应用推送。")
        return False
    
    url = f"https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token={token}"
    data = {
        "touser": os.getenv("TO_USER", "@all"),
        "msgtype": "text",
        "agentid": os.getenv("AGENT_ID"),
        "text": {
            "content": content
        },
        "safe": 0
    }
    res = requests.post(url, json=data).json()
    return res.get("errcode") == 0

def send_by_webhook(content):
    """通过企业微信机器人 Webhook 发送消息"""
    webhook_url = os.getenv("WECHAT_WEBHOOK_URL")
    if not webhook_url:
        print("未配置 Webhook 地址，跳过 Webhook 推送。")
        return False
    
    data = {
        "msgtype": "text",
        "text": {
            "content": content
        }
    }
    res = requests.post(webhook_url, json=data).json()
    return res.get("errcode") == 0

def notify(content):
    """统一推送入口"""
    print("正在尝试通过企业微信推送...")
    if send_by_app(content):
        print("应用推送成功！")
    elif send_by_webhook(content):
        print("Webhook 推送成功！")
    else:
        print("推送失败，请检查 .env 配置。")

if __name__ == "__main__":
    notify("测试消息：今日深度日报已生成。")
