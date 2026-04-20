import os
import time
from google import genai
from dotenv import load_dotenv

load_dotenv()

def summarize_news(news_list):
    """使用 Gemini 最新版 SDK 对新闻进行总结 (带配额自动回退机制)"""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("错误: 未找到 GEMINI_API_KEY 环境变.")
        return None
    
    client = genai.Client(api_key=api_key, http_options={'api_version': 'v1'})
    
    # 获取可用模型列表
    try:
        models = list(client.models.list())
        available_model_names = [m.name for m in models]
        print(f"检测到可用模型: {available_model_names[:5]}...")
    except Exception as e:
        print(f"获取模型列表失败: {e}")
        available_model_names = []

    # 定义尝试顺序：1.5-flash 最稳，配额最多；2.0 次之；1.5-pro 兜底
    # 注意：SDK 返回的名字可能包含 'models/' 前缀
    attempt_models = ["gemini-1.5-flash", "gemini-2.0-flash", "gemini-1.5-pro"]
    
    # 实际要尝试的列表
    to_try = []
    for m in attempt_models:
        for full_name in available_model_names:
            if m in full_name:
                to_try.append(full_name)
                break
    
    if not to_try:
        to_try = ["gemini-1.5-flash"] # 最后的强制兜底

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

    for model_path in to_try:
        try:
            print(f"正在尝试使用模型: {model_path}...")
            response = client.models.generate_content(
                model=model_path,
                contents=prompt
            )
            if response.text:
                return response.text
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
                print(f"模型 {model_path} 配额用尽 (429)，尝试下一个备用模型...")
                time.sleep(2) # 稍微停顿一下
                continue
            else:
                print(f"模型 {model_path} 调用出错: {e}")
                continue
    
    print("所有可用模型均无法生成内容（可能是 API Key 全局配额已耗尽）。")
    return None

if __name__ == "__main__":
    test_news = [{"source": "微博", "title": "测试新闻", "url": ""}]
    print(summarize_news(test_news))
