from news_search import search_news
from tiers import get_tier, host

q = input("Search news: ")
results = search_news(q, limit=30)

seen = {}
for r in results:
    h = host(r["domain"])
    if h and h not in seen:
        seen[h] = (get_tier(r["domain"]), r["source"])

counts = {"S+": 0, "A": 0, "B": 0, "C": 0}
for tier, name in seen.values():
    counts[tier] += 1

print(f"{len(results)} articles from {len(seen)} outlets")
print(counts)
order = {"S+": 0, "A": 1, "B": 2, "C": 3}
for tier, name in sorted(seen.values(), key=lambda x: order[x[0]]):
    print(f"[{tier}] {name}")