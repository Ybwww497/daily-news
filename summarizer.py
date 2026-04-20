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
    你是一个资深的新闻分析师。请对以下微博和知乎的热榜新闻进行汇总，并以“深度分析”风格输出一份日报。
    
    要求：
    1. 风格：专业、深刻，分析事件背后的社会心理、行业趋势或潜在影响。
    2. 结构：
       - 【核心聚焦】：挑出 2-3 个最值得关注的事件进行深度点评。
       - 【趋势洞察】：分析当下社会关注点的变化或隐含的社会逻辑。
       - 【金句提炼】：提炼一句话总结今日热点氛围。
    3. 语言：简洁有力，富有洞察力。
    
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
