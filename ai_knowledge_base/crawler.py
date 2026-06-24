import requests
import time
from config import HN_MAX_RESULTS, ARXIV_MAX_RESULTS
from database import get_connection, save_article, get_all_articles

# AI 关键词——标题包含这些才抓
AI_KEYWORDS = [
    "AI", "artificial intelligence", "machine learning", "deep learning",
    "GPT", "LLM", "neural", "transformer", "language model",
    "chatbot", "RAG", "agent", "openai", "anthropic", "gemini",
]

def fetch_hn_stories(max_results=HN_MAX_RESULTS, existing_urls=None):
    """从 Hacker News 获取 AI 相关热门文章
    existing_urls: 已爬过的 URL 集合，用来跳过重复
    """
    if existing_urls is None:
        existing_urls = set()
    # 1. 获取热门文章 ID 列表
    resp = requests.get(
        "https://hacker-news.firebaseio.com/v0/topstories.json",
        timeout=10
    )
    story_ids = resp.json()[:max_results]
    articles = []
    for sid in story_ids:
        # 2. 逐篇获取详情
        resp = requests.get(
            f"https://hacker-news.firebaseio.com/v0/item/{sid}.json",
            timeout=10
        )
        data = resp.json()
        if not data:
            continue

        # 3. 过滤：必须是文章、有标题、有链接
        title = data.get("title", "")
        url = data.get("url", "")
        if data.get("type") != "story" or not title or not url:
            continue

        # 跳过已爬过的文章，省一次 API 调用
        if url in existing_urls:
            continue

        # 4. 检查标题是否和 AI 相关
        title_lower = title.lower()
        if not any(kw.lower() in title_lower for kw in AI_KEYWORDS):
            continue

        articles.append({
            "source": "hackernews",
            "title": title,
            "url": url,
            "summary": f"热度: {data.get('score', 0)} 分",
            "published_at": time.strftime(
                "%Y-%m-%d %H:%M:%S",
                time.gmtime(data.get("time", 0))
            )
        })
        time.sleep(0.3)  # 别打挂 API
    
    return articles
         

def crawl_and_store_hn(max_results=HN_MAX_RESULTS):
    """爬 HN → 存数据库 → 返回新增数量"""
    conn = get_connection()

    # 先查已有 URL，爬的时候跳过
    existing_urls = set()
    for row in get_all_articles(conn):
        existing_urls.add(row["url"])

    articles = fetch_hn_stories(max_results, existing_urls)

    new_count = 0
    for a in articles:
        article_id = save_article(conn, a)
        if article_id:
            new_count += 1

    conn.close()
    print(f"HN 爬取完成，新增 {new_count}/{len(articles)} 篇（已跳过 {len(existing_urls)} 篇）")
    return new_count
