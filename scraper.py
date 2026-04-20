import time
import random
import requests
from playwright.sync_api import sync_playwright

# 模拟真实的浏览器请求头
USER_AGENT_DESKTOP = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
USER_AGENT_MOBILE = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1"

def scrape_weibo_hot():
    """抓取微博热搜前 10 名"""
    hot_topics = []
    # 尝试 1: 使用微博 AJAX API (通常更稳定)
    try:
        url = "https://weibo.com/ajax/side/hotSearch"
        headers = {
            "User-Agent": USER_AGENT_DESKTOP,
            "Referer": "https://weibo.com/",
            "Accept": "application/json, text/plain, */*"
        }
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            realtime = data.get("data", {}).get("realtime", [])
            for item in realtime[:10]:
                title = item.get("word")
                href = f"https://s.weibo.com/weibo?q=%23{title}%23"
                if title:
                    hot_topics.append({"source": "微博", "title": title, "url": href})
            if hot_topics:
                print("微博抓取成功 (API 模式)")
                return hot_topics
    except Exception as e:
        print(f"微博 API 抓取失败: {e}，尝试使用 Playwright...")

    # 尝试 2: 使用 Playwright (降级方案)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(user_agent=USER_AGENT_DESKTOP)
            page = context.new_page()
            page.goto("https://s.weibo.com/top/summary", wait_until="load", timeout=30000)
            page.wait_for_selector(".td-02 a", timeout=15000)
            links = page.query_selector_all(".td-02 a")[:10]
            for link in links:
                title = link.inner_text()
                href = "https://s.weibo.com" + link.get_attribute("href")
                if title and href:
                    hot_topics.append({"source": "微博", "title": title, "url": href})
            browser.close()
            if hot_topics:
                print("微博抓取成功 (Playwright 模式)")
    except Exception as e:
        print(f"微博 Playwright 抓取失败: {e}")
    return hot_topics

def scrape_zhihu_hot():
    """抓取知乎热榜前 10 名"""
    hot_topics = []
    # 对于知乎，移动端页面通常反爬较松
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            # 使用 iPhone 的 User-Agent
            context = browser.new_context(
                user_agent=USER_AGENT_MOBILE,
                viewport={'width': 375, 'height': 667},
                is_mobile=True
            )
            page = context.new_page()
            
            # 注入脚本隐藏自动化特征
            page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            # 访问移动端热榜
            # 移动端热榜 URL
            page.goto("https://www.zhihu.com/hot", wait_until="load", timeout=30000)
            time.sleep(3) # 等待渲染
            
            # 如果被重定向，尝试直接抓取页面内容
            if "signin" in page.url:
                print("知乎仍然重定向到登录页，尝试备用方案...")
            
            # 尝试多种选择器
            selectors = [".HotItem-content", ".HotList-item", ".Card", ".ContentItem"]
            items = []
            for selector in selectors:
                items = page.query_selector_all(selector)
                if items:
                    break
            
            if items:
                for item in items[:10]:
                    # 尝试获取标题
                    title_node = item.query_selector(".HotItem-title") or item.query_selector("h2") or item.query_selector(".ContentItem-title")
                    if not title_node: continue
                    title = title_node.inner_text()
                    
                    # 尝试获取链接
                    link_node = item.query_selector("a")
                    href = link_node.get_attribute("href") if link_node else "#"
                    if not href.startswith("http"):
                        href = "https://www.zhihu.com" + href
                    
                    hot_topics.append({"source": "知乎", "title": title, "url": href})
            
            if not hot_topics:
                # 最后的挣扎：尝试直接抓取所有 <a> 标签中包含 question 的
                links = page.query_selector_all("a[href*='question']")
                seen_titles = set()
                for link in links:
                    title = link.inner_text().strip()
                    href = link.get_attribute("href")
                    if title and len(title) > 5 and title not in seen_titles:
                        if not href.startswith("http"):
                            href = "https://www.zhihu.com" + href
                        hot_topics.append({"source": "知乎", "title": title, "url": href})
                        seen_titles.add(title)
                        if len(hot_topics) >= 10: break

            browser.close()
            if hot_topics:
                print("知乎抓取成功")
    except Exception as e:
        print(f"知乎抓取出现异常: {e}")
    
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
