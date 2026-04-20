import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

def get_access_token():
    """获取企业微信应用 Access Token"""
    corp_id = os.getenv("CORP_ID")
    corp_secret = os.getenv("CORP_SECRET")
    proxy_url = os.getenv("WECHAT_PROXY_URL", "https://qyapi.weixin.qq.com")
    
    if not corp_id or not corp_secret:
        return None
    
    url = f"{proxy_url}/cgi-bin/gettoken?corpid={corp_id}&corpsecret={corp_secret}"
    try:
        res = requests.get(url, timeout=10).json()
        return res.get("access_token")
    except Exception as e:
        print(f"获取 Access Token 失败: {e}")
        return None

def send_by_app(content):
    """通过企业微信自建应用发送消息"""
    token = get_access_token()
    agent_id = os.getenv("AGENT_ID")
    proxy_url = os.getenv("WECHAT_PROXY_URL", "https://qyapi.weixin.qq.com")
    
    if not token or not agent_id:
        print("未配置企业微信应用参数 (CORP_ID, CORP_SECRET, AGENT_ID)，跳过推送。")
        return False
    
    url = f"{proxy_url}/cgi-bin/message/send?access_token={token}"
    data = {
        "touser": os.getenv("TO_USER", "@all"),
        "msgtype": "markdown", # 改用 markdown 格式，体验更好
        "agentid": agent_id,
        "markdown": {
            "content": content
        },
        "safe": 0
    }
    
    try:
        res = requests.post(url, json=data, timeout=10).json()
        if res.get("errcode") == 0:
            return True
        else:
            print(f"应用推送失败: {res.get('errmsg')}")
            return False
    except Exception as e:
        print(f"应用推送异常: {e}")
        return False

def notify(content):
    """统一推送入口 (仅保留应用推送)"""
    print("正在通过企业微信自建应用推送...")
    if send_by_app(content):
        print("应用推送成功！")
    else:
        print("推送未成功，请检查 .env 配置或 GitHub Secrets 中的 CORP_ID, CORP_SECRET, AGENT_ID。")

if __name__ == "__main__":
    notify("测试消息：今日深度日报推送测试。")
