import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

def summarize_news(news_list):
    """使用 Gemini 对新闻进行深度总结 (强制使用 v1 版本)"""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("错误: 未找到 GEMINI_API_KEY 环境变.")
        return None
    
    # 强制指定 v1 版本，避免 v1beta 带来的模型找不到问题
    client = genai.Client(api_key=api_key, http_options={'api_version': 'v1'})
    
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
        # 使用更具体的模型全名
        response = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=prompt
        )
        return response.text
    except Exception as e:
        print(f"Gemini 生成失败: {e}")
        # 如果 v1 还是 404，尝试使用另一个常用模型名作为后备
        try:
            print("尝试备用模型名...")
            response = client.models.generate_content(
                model="gemini-1.5-pro",
                contents=prompt
            )
            return response.text
        except:
            return None

if __name__ == "__main__":
    # 测试数据
    test_news = [
        {"source": "微博", "title": "某大厂宣布全员涨薪", "url": ""},
        {"source": "知乎", "title": "如何评价某电影首日票房破亿？", "url": ""}
    ]
    result = summarize_news(test_news)
    if result:
        print(result)
