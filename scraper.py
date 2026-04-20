import time
import requests
from playwright.sync_api import sync_playwright

USER_AGENT_DESKTOP = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"

def scrape_weibo_hot():
    """抓取微博热搜前 10 名"""
    hot_topics = []
    try:
        url = "https://weibo.com/ajax/side/hotSearch"
        headers = {"User-Agent": USER_AGENT_DESKTOP, "Referer": "https://weibo.com/"}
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
                print("微博抓取成功 (API)")
                return hot_topics
    except Exception as e:
        print(f"微博抓取异常: {e}")
    return hot_topics

def scrape_zhihu_hot():
    """抓取知乎热榜前 10 名"""
    hot_topics = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(user_agent=USER_AGENT_DESKTOP)
            page = context.new_page()
            
            # 使用 知乎 Billboard 页面，通常反爬较松
            page.goto("https://www.zhihu.com/billboard", wait_until="load", timeout=30000)
            time.sleep(3) 
            
            # 知乎 Billboard 页面的结构
            items = page.query_selector_all(".Billboard-content")
            if items:
                for item in items[:10]:
                    title_node = item.query_selector(".Billboard-title")
                    if not title_node: continue
                    title = title_node.inner_text()
                    
                    link_node = item.query_selector("a")
                    href = link_node.get_attribute("href") if link_node else "#"
                    if not href.startswith("http"):
                        href = "https://www.zhihu.com" + href
                    
                    hot_topics.append({"source": "知乎", "title": title, "url": href})
            
            # 如果 Billboard 没内容，尝试旧的 Hot 页面但绕过登录
            if not hot_topics:
                page.goto("https://www.zhihu.com/hot", wait_until="load", timeout=30000)
                time.sleep(3)
                links = page.query_selector_all("a[href*='question']")
                seen = set()
                for link in links:
                    title = link.inner_text().strip()
                    if title and len(title) > 5 and title not in seen:
                        href = link.get_attribute("href")
                        if not href.startswith("http"): href = "https://www.zhihu.com" + href
                        hot_topics.append({"source": "知乎", "title": title, "url": href})
                        seen.add(title)
                        if len(hot_topics) >= 10: break

            browser.close()
            if hot_topics:
                print("知乎抓取成功")
    except Exception as e:
        print(f"知乎抓取异常: {e}")
    return hot_topics

def get_all_hot_news():
    print("正在爬取微博热搜...")
    weibo = scrape_weibo_hot()
    print("正在爬取知乎热榜...")
    zhihu = scrape_zhihu_hot()
    return weibo + zhihu

if __name__ == "__main__":
    news = get_all_hot_news()
    for n in news:
        print(f"[{n['source']}] {n['title']}")
