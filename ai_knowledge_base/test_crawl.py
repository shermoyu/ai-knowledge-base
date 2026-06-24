import sys
sys.path.insert(0, ".")
from crawler import fetch_hn_stories

r = fetch_hn_stories(30)
print(f"30篇中找到 {len(r)} 篇 AI 相关")
for a in r:
    print(f"  [{a['source']}] {a['title'][:50]}")
