import requests
from playwright.sync_api import sync_playwright

def scrape_weibo_hot():
    """抓取微博热搜前 10 名"""
    hot_topics = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto("https://s.weibo.com/top/summary")
        # 等待热搜列表加载
        page.wait_for_selector(".td-02 a")
        # 提取前 10 个热点
        links = page.query_selector_all(".td-02 a")[:10]
        for link in links:
            title = link.inner_text()
            href = "https://s.weibo.com" + link.get_attribute("href")
            hot_topics.append({"source": "微博", "title": title, "url": href})
        browser.close()
    return hot_topics

def scrape_zhihu_hot():
    """抓取知乎热榜前 10 名"""
    hot_topics = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto("https://www.zhihu.com/hot")
        page.wait_for_selector(".HotItem-content")
        items = page.query_selector_all(".HotItem-content")[:10]
        for item in items:
            title_node = item.query_selector(".HotItem-title")
            title = title_node.inner_text()
            link_node = item.query_selector("a")
            href = link_node.get_attribute("href")
            hot_topics.append({"source": "知乎", "title": title, "url": href})
        browser.close()
    return hot_topics

def get_all_hot_news():
    """汇总热搜数据"""
    print("正在爬取微博热搜...")
    weibo = scrape_weibo_hot()
    print("正在爬取知乎热榜...")
    zhihu = scrape_zhihu_hot()
    return weibo + zhihu

if __name__ == "__main__":
    news = get_all_hot_news()
    for n in news:
        print(f"[{n['source']}] {n['title']}: {n['url']}")
