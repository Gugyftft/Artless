from nltk.stem import PorterStemmer

from news_search import search_news
from preprocess import clean_text
from tiers import get_tier

stemmer = PorterStemmer()


def key_words(text):
    return {stemmer.stem(w) for w in clean_text(text).split()}


def strip_outlet(title):
    return title.rsplit(" - ", 1)[0]


def score_articles(claim, articles):
    claim_words = key_words(claim)
    if not claim_words:
        return []
    scored = []
    for a in articles:
        words = key_words(strip_outlet(a["title"]))
        scored.append((len(claim_words & words) / len(claim_words), a))
    return sorted(scored, key=lambda x: -x[0])


if __name__ == "__main__":
    claim = input("Claim: ")
    articles = search_news(claim, limit=30)
    scored = score_articles(claim, articles)
    matches = [x for x in scored if x[0] == 1.0]
    related = [x for x in scored if x[0] < 1.0][:5]

    print(f"\nMATCHING ({len(matches)})")
    for s, a in matches:
        print(f"  [{get_tier(a['domain'])}] {a['source']} - {a['title']}")
    print(f"\nRELATED, not a match (top {len(related)})")
    for s, a in related:
        print(f"  {s:.0%} [{get_tier(a['domain'])}] {a['source']} - {a['title']}")