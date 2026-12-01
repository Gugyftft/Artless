import feedparser
from urllib.parse import quote


def search_news(query, limit=10):
    url = (
        "https://news.google.com/rss/search?"
        f"q={quote(query)}&hl=en-IN&gl=IN&ceid=IN:en"
    )
    feed = feedparser.parse(url)
    results = []
    for e in feed.entries[:limit]:
        results.append({
            "title": e.title,
            "source": e.get("source", {}).get("title", "unknown"),
            "domain": e.get("source", {}).get("href", ""),
            "url": e.link,
            "published": e.get("published", ""),
        })
    return results


if __name__ == "__main__":
    q = input("Search news: ")
    for r in search_news(q):
        print(f"- {r['title']}")
        print(f"  {r['source']} | {r['domain']} | {r['published']}")
        print(f"  {r['url']}\n")