import os
import re

import requests
from dotenv import load_dotenv

from preprocess import STOPWORDS

load_dotenv()
KEY = os.getenv("FACTCHECK_API_KEY")

EXTRA = {"viral", "video", "clip", "shows", "show", "said", "says", "claim", "claims"}


def search_factchecks(query, lang="en"):
    r = requests.get(
        "https://factchecktools.googleapis.com/v1alpha1/claims:search",
        params={"query": query, "languageCode": lang, "key": KEY, "pageSize": 10},
        timeout=15,
    )
    r.raise_for_status()
    return r.json().get("claims", [])


def variants(claim):
    words = [w for w in re.findall(r"[A-Za-z0-9']+", claim)
             if w.lower() not in STOPWORDS and w.lower() not in EXTRA]
    out = [claim]
    if len(words) > 3:
        out.append(" ".join(words[:3]))
        out.append(" ".join(words[-3:]))
    elif words:
        out.append(" ".join(words))
    return list(dict.fromkeys(out))


def search_smart(claim, lang="en"):
    seen, out = set(), []
    for q in variants(claim):
        for c in search_factchecks(q, lang):
            url = c.get("claimReview", [{}])[0].get("url")
            if url in seen:
                continue
            seen.add(url)
            out.append(c)
    return out


if __name__ == "__main__":
    q = input("Claim: ")
    claims = search_smart(q)
    if not claims:
        print("No fact-checks found.")
    for c in claims:
        for rev in c.get("claimReview", []):
            print(f"{rev['publisher']['name']}: {rev.get('textualRating')}")
            print(f"  Claim: {c.get('text')}")
            print(f"  {rev['url']}\n")