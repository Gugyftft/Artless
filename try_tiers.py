from news_search import search_news
from tiers import get_tier

q = input("Search news: ")
for r in search_news(q):
    print(f"[{get_tier(r['domain'])}] {r['source']} - {r['title']}")