import os
import requests
from dotenv import load_dotenv

# 加载本地 .env 文件 (如果你本地有的话)
load_dotenv()

def test_push():
    # 这里你可以直接手动填入你的真实数据进行本地测试
    # 或者确保你本地 .env 文件里有这两个变量
    app_token = os.getenv("AT_BMpdarEVMOt7hK8NmJoBIK9J4zGwKRo0") or "在这里填入你的 AT_xxx"
    uid = os.getenv("UID_3etpqlTnrGA31YOU4stIoLAgQRPN") or "在这里填入你的 UID_xxx"
    
    print(f"正在测试推送...")
    print(f"使用 AppToken: {app_token[:10]}...")
    print(f"使用 UID: {uid}")
    
    url = "https://wxpusher.zjiecode.com/api/send/message"
    data = {
        "appToken": app_token,
        "content": "<h1>这是一条来自 Daily News 的测试消息</h1><p>如果你收到了这条消息，说明配置完全正确！</p>",
        "summary": "本地测试推送",
        "contentType": 2, # 2 是 html
        "uids": [uid]
    }
    
    try:
        response = requests.post(url, json=data, timeout=10)
        res_json = response.json()
        print(f"\n接口返回结果: {res_json}")
        
        if res_json.get("code") == 1000:
            print("\n✅ 发送指令已成功送达 WxPusher 服务器！")
            print("请检查手机：")
            print("1. 微信是否关注了『WxPusher消息推送』公众号？")
            print("2. 在 WxPusher 后台『用户列表』中，你的 UID 状态是否正常？")
            print("3. 你是否已经扫码订阅了你创建的那个『应用』？")
        else:
            print(f"\n❌ 发送失败，错误原因: {res_json.get('msg')}")
            
    except Exception as e:
        print(f"\n网络异常: {e}")

if __name__ == "__main__":
    test_push()
