import time
import random
from playwright.sync_api import sync_playwright

# 模拟真实的浏览器请求头，防止被识别为机器人
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"

def scrape_weibo_hot():
    """抓取微博热搜前 10 名"""
    hot_topics = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            # 设置特殊的上下文，包含 User-Agent
            context = browser.new_context(user_agent=USER_AGENT)
            page = context.new_page()
            
            # 访问微博热搜
            page.goto("https://s.weibo.com/top/summary", wait_until="networkidle")
            page.wait_for_selector(".td-02 a", timeout=15000)
            
            links = page.query_selector_all(".td-02 a")[:10]
            for link in links:
                title = link.inner_text()
                href = "https://s.weibo.com" + link.get_attribute("href")
                if title and href:
                    hot_topics.append({"source": "微博", "title": title, "url": href})
            browser.close()
    except Exception as e:
        print(f"微博抓取失败: {e}")
    return hot_topics

def scrape_zhihu_hot():
    """抓取知乎热榜前 10 名"""
    hot_topics = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(user_agent=USER_AGENT)
            page = context.new_page()
            
            # 访问知乎热榜
            # 增加一点随机延迟，模拟真人操作
            page.goto("https://www.zhihu.com/hot", wait_until="domcontentloaded")
            time.sleep(random.uniform(2, 4))
            
            # 检查是否被重定向到登录页
            if "signin" in page.url:
                print("警告: 知乎要求登录，尝试跳过选择器等待...")
            
            # 使用更稳健的等待方式
            try:
                page.wait_for_selector(".HotItem-content", timeout=10000)
                items = page.query_selector_all(".HotItem-content")[:10]
                for item in items:
                    title_node = item.query_selector(".HotItem-title")
                    title = title_node.inner_text() if title_node else "无标题"
                    link_node = item.query_selector("a")
                    href = link_node.get_attribute("href") if link_node else "#"
                    hot_topics.append({"source": "知乎", "title": title, "url": href})
            except:
                print("知乎页面结构未找到，可能被反爬策略拦截。")
                
            browser.close()
    except Exception as e:
        print(f"知乎抓取失败: {e}")
    return hot_topics

def get_all_hot_news():
    """汇总热搜数据"""
    print("正在爬取微博热搜...")
    weibo = scrape_weibo_hot()
    
    print("正在爬取知乎热榜...")
    zhihu = scrape_zhihu_hot()
    
    all_news = weibo + zhihu
    if not all_news:
        print("所有平台抓取均失败，请检查网络或反爬策略。")
    return all_news

if __name__ == "__main__":
    news = get_all_hot_news()
    for n in news:
        print(f"[{n['source']}] {n['title']}")
