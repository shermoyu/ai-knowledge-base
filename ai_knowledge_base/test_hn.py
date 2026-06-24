import requests, json

ids = requests.get(
    "https://hacker-news.firebaseio.com/v0/topstories.json",
    timeout=10
).json()[:10]

for sid in ids:
    d = requests.get(
        f"https://hacker-news.firebaseio.com/v0/item/{sid}.json",
        timeout=10
    ).json()
    title = d.get("title", "无标题")
    type_ = d.get("type", "?")
    url = d.get("url", "")
    print(f"[{type_}] {title[:60]}")
    if url:
        print(f"    链接: {url[:60]}")
