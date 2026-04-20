import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

def summarize_news(news_list):
    """使用 Gemini 稳定版 SDK 对新闻进行总结"""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("错误: 未找到 GEMINI_API_KEY 环境变.")
        return None
    
    genai.configure(api_key=api_key)
    
    # 动态检测可用模型，解决 404 问题
    try:
        available_models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        print(f"检测到可用模型: {available_models[:3]}...") # 打印前 3 个以确认
        
        # 优先使用 flash，然后是 pro
        model_name = None
        for m in ['models/gemini-1.5-flash', 'models/gemini-1.5-pro', 'models/gemini-pro']:
            if m in available_models:
                model_name = m
                break
        
        if not model_name:
            model_name = available_models[0] # 兜底，用第一个支持的模型
            
        print(f"正在使用模型: {model_name}")
        model = genai.GenerativeModel(model_name)
        
    except Exception as e:
        print(f"无法获取模型列表: {e}，尝试使用默认名...")
        model = genai.GenerativeModel('gemini-1.5-flash')
    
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
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Gemini 生成失败: {e}")
        return None

if __name__ == "__main__":
    test_news = [{"source": "微博", "title": "测试新闻", "url": ""}]
    print(summarize_news(test_news))
