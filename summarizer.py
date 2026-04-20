import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

def summarize_news(news_list):
    """使用 Gemini 最新版 SDK 对新闻进行总结"""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("错误: 未找到 GEMINI_API_KEY 环境变.")
        return None
    
    # 使用 v1 版本以获得更好的模型兼容性
    client = genai.Client(api_key=api_key, http_options={'api_version': 'v1'})
    
    # 动态获取可用模型名
    try:
        models = list(client.models.list())
        # 寻找支持生成内容的模型
        available_model_names = [m.name for m in models]
        print(f"检测到可用模型: {available_model_names[:3]}...")
        
        # 优先顺序
        target_model = None
        for m in ["gemini-2.0-flash", "gemini-1.5-flash", "gemini-1.5-pro"]:
            # SDK 返回的名字可能带 models/ 前缀也可能不带，做个兼容
            if any(m in name for name in available_model_names):
                target_model = m
                break
        
        if not target_model:
            target_model = "gemini-1.5-flash" # 兜底
            
        print(f"正在使用模型: {target_model}")
        
    except Exception as e:
        print(f"获取模型列表失败: {e}，尝试使用 gemini-1.5-flash")
        target_model = "gemini-1.5-flash"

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
    
    try:
        response = client.models.generate_content(
            model=target_model,
            contents=prompt
        )
        return response.text
    except Exception as e:
        print(f"Gemini 生成失败: {e}")
        return None

if __name__ == "__main__":
    test_news = [{"source": "微博", "title": "测试新闻", "url": ""}]
    print(summarize_news(test_news))
