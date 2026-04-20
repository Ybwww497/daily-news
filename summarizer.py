import os
import time
from google import genai
from dotenv import load_dotenv

load_dotenv()

def summarize_news(news_list):
    """使用 Gemini 最新版 SDK，针对 2.5 测试版模型优化"""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("错误: 未找到 GEMINI_API_KEY 环境变.")
        return None
    
    client = genai.Client(api_key=api_key)
    
    # 根据您日志中显示的可用列表，重新定义尝试顺序
    # 既然 2.0 全部报 limit:0，我们尝试最前面出现的 2.5 系列
    attempt_models = [
        "gemini-2.5-flash", 
        "gemini-2.5-pro",
        "gemini-2.0-flash-lite-001",
        "gemini-1.5-flash", # 强制尝试，不带 models/ 前缀
        "models/gemini-1.5-flash" # 带上前缀再试一次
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
            if "429" in error_msg:
                print(f"模型 {model_name} 配额不足 (429)，尝试下一个...")
            elif "404" in error_msg:
                print(f"模型 {model_name} 未找到 (404)，尝试下一个...")
            else:
                print(f"模型 {model_name} 报错: {error_msg[:100]}")
            continue
    
    print("所有模型均不可用。提示：如果 2.0 和 2.5 都报 429，说明您的 Key 暂时没有免费配额。")
    return None

if __name__ == "__main__":
    test_news = [{"source": "微博", "title": "测试新闻", "url": ""}]
    print(summarize_news(test_news))
