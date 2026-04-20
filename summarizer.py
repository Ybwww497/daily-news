import os
import time
from google import genai
from dotenv import load_dotenv

load_dotenv()

def summarize_news(news_list):
    """使用 Gemini 最新版 SDK，优先尝试 Lite 模型和 1.5-Flash"""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("错误: 未找到 GEMINI_API_KEY 环境变.")
        return None
    
    # 不强制指定 v1，让 SDK 自动适配
    client = genai.Client(api_key=api_key)
    
    # 重新定义尝试顺序，加入 Lite 模型
    # 从您的日志看，您的账户对 2.0-lite 和 2.0-flash-001 可能更有权限
    attempt_models = [
        "gemini-2.0-flash-lite-001",
        "gemini-2.0-flash-001",
        "gemini-1.5-flash",
        "gemini-2.0-flash",
        "gemini-1.5-pro"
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
            response = client.models.generate_content(
                model=model_name,
                contents=prompt
            )
            if response and response.text:
                return response.text
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
                print(f"模型 {model_name} 配额不足，尝试下一个...")
                continue
            elif "404" in error_msg or "not found" in error_msg.lower():
                print(f"模型 {model_name} 不存在，尝试下一个...")
                continue
            else:
                print(f"调用 {model_name} 时出现意外错误: {error_msg[:100]}")
                continue
    
    print("抱歉，所有尝试过的 Gemini 模型目前都不可用。")
    return None

if __name__ == "__main__":
    test_news = [{"source": "微博", "title": "测试新闻", "url": ""}]
    print(summarize_news(test_news))
