from scraper import get_all_hot_news
from summarizer import summarize_news
from notifier import notify

def run_daily_news():
    print("=== 每日深度日报系统启动 ===")
    
    # 1. 抓取新闻
    news_list = get_all_hot_news()
    if not news_list:
        print("未能获取到新闻，流程中止。")
        return
    
    # 2. 调用 Gemini 进行分析
    print("正在调用 Gemini 进行深度分析...")
    summary = summarize_news(news_list)
    if not summary:
        print("Gemini 分析失败，流程中止。")
        return
    
    # 3. 推送结果
    final_content = f"📅 今日深度日报\n\n{summary}\n\n(来自微博/知乎热榜)"
    notify(final_content)
    
    print("=== 日报生成并发送成功 ===")

if __name__ == "__main__":
    run_daily_news()
