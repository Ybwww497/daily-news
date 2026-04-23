import os
import time
from google import genai
from dotenv import load_dotenv

load_dotenv()

def summarize_news(news_list):
    """使用 Gemini 最新版 SDK，针对 3.0 预览版模型进行优化"""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("错误: 未找到 GEMINI_API_KEY 环境变.")
        return None
    
    client = genai.Client(api_key=api_key)
    
    # 按照您的要求，优先尝试 gemini-3-flash-preview
    attempt_models = [
        "gemini-3-flash-preview",
        "gemini-2.5-flash", 
        "gemini-2.5-pro",
        "gemini-2.0-flash-lite-001",
        "gemini-1.5-flash"
    ]
    
    # 构建 Prompt
    news_text = ""
    for idx, item in enumerate(news_list, 1):
        news_text += f"{idx}. [{item['source']}] {item['title']}\n"
    
    prompt = f"""
    你是一个资深的新闻分析师。请对以下微博和知乎的热榜新闻进行深度汇总，生成一份详尽的日报。
    
    输出结构要求如下：
    
    一、【今日核心资讯】
    请从提供的列表中挑选出 10 个最重要或热度最高的事件。对于每一个事件，请分别进行客观阐述，要求：
    1. 风格：纯客观、中立，不带任何感情色彩和主观评论。
    2. 篇幅：每个事件的阐述字数在 150 字左右。
    3. 内容：包含事件的起因、目前进展以及产生的结果/影响。
    
    二、【深度洞察与意义】
    在完成上述事实阐述后，请结合今日所有热点，进行以下两个视角的深度分析：
    1. 【商业/科技视角】：分析这些热点背后隐藏的行业趋势、商业逻辑或技术演进。
    2. 【社会/民生视角】：分析这些事件反映出的大众心理、情绪变化、社会规律或对普通人生活的潜在影响。
    
    三、【今日金句】
    提炼一句话总结今日整体的热点氛围或核心逻辑。
    
    新闻列表：
    {news_text}
    """

    for model_name in attempt_models:
        try:
            print(f"正在尝试使用模型: {model_name}...")
            # 针对 503 (繁忙) 或短暂 429 进行一次快速重试
            for retry in range(2):
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=prompt
                    )
                    if response and response.text:
                        return response.text
                except Exception as e:
                    if "503" in str(e) and retry == 0:
                        print(f"模型 {model_name} 繁忙，5秒后重试...")
                        time.sleep(5)
                        continue
                    raise e # 抛出给外层处理
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg:
                print(f"模型 {model_name} 配额不足 (429)，尝试下一个...")
            elif "404" in error_msg:
                print(f"模型 {model_name} 未找到 (404)，尝试下一个...")
            else:
                print(f"模型 {model_name} 报错: {error_msg[:100]}")
            continue
    
    print("所有模型均不可用。提示：如果 3.0 和 2.x 都报 429/404，请确认您的 API Key 是否有效。")
    return None

if __name__ == "__main__":
    test_news = [{"source": "微博", "title": "测试新闻", "url": ""}]
    print(summarize_news(test_news))
