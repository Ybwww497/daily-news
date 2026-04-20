import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

def send_by_wxpusher(content):
    """通过 WxPusher 推送到个人微信 (推荐方案)"""
    app_token = os.getenv("WXPUSHER_APP_TOKEN")
    uids = os.getenv("WXPUSHER_UID")
    
    if not app_token or not uids:
        print("未配置 WXPUSHER_APP_TOKEN 或 WXPUSHER_UID，跳过推送。")
        return False
    
    url = "https://wxpusher.zjiecode.com/api/send/message"
    
    # 构造请求数据 (支持 html 和 markdown)
    data = {
        "appToken": app_token,
        "content": content,
        "summary": "今日深度日报生成成功", # 微信消息列表显示的预览
        "contentType": 3, # 1表示文字，2表示html(默认)，3表示markdown
        "uids": [uids] # 这里是数组，可以发给多人
    }
    
    try:
        res = requests.post(url, json=data, timeout=10).json()
        if res.get("code") == 1000: # WxPusher 成功码是 1000
            return True
        else:
            print(f"WxPusher 推送失败: {res.get('msg')}")
            return False
    except Exception as e:
        print(f"WxPusher 推送异常: {e}")
        return False

def get_access_token():
    """获取企业微信应用 Access Token (备用方案)"""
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
    """通过企业微信自建应用发送消息 (备用方案)"""
    token = get_access_token()
    agent_id = os.getenv("AGENT_ID")
    proxy_url = os.getenv("WECHAT_PROXY_URL", "https://qyapi.weixin.qq.com")
    
    if not token or not agent_id:
        return False
    
    url = f"{proxy_url}/cgi-bin/message/send?access_token={token}"
    data = {
        "touser": os.getenv("TO_USER", "@all"),
        "msgtype": "markdown",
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
    """统一推送入口"""
    # 1. 优先尝试 WxPusher 方式 (无 IP 限制，推送到微信)
    print("正在尝试通过 WxPusher 推送到个人微信...")
    if send_by_wxpusher(content):
        print("WxPusher 推送成功！")
        return

    # 2. 备选方案：企业微信应用方式 (受 IP 限制)
    print("正在尝试通过企业微信自建应用推送...")
    if send_by_app(content):
        print("应用推送成功！")
    else:
        print("推送未成功，请检查配置。推荐使用 WXPUSHER_APP_TOKEN。")

if __name__ == "__main__":
    notify("测试消息：今日深度日报推送测试。")
