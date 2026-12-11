import time
from nltk.stem import PorterStemmer
import re
from factcheck import search_smart
from preprocess import STOPWORDS

from datetime import datetime

stemmer = PorterStemmer()

FALSE_WORDS = ("false", "fake", "incorrect", "pants on fire", "no evidence",
               "not true", "not accurate", "do not", "does not",
               "untrue", "inaccurate", "not correct")
MIXED_WORDS = ("misleading", "missing context", "mixture", "partly",
               "unproven", "mostly", "half")
TRUE_WORDS = ("true", "correct", "accurate")
MEDIA = {"video", "photo", "imag", "clip", "viral", "screenshot",
         "post", "messag", "graphic"}
VALUE = {"true": 100, "mixed": 50, "false": 0}
NAMES = {"false": "False", "mixed": "Mixed", "true": "True"}


def words(text):
    """Words that matter. Numbers stay, so G20 and 2023 are not thrown away."""
    t = re.sub(r"(?<=\d),(?=\d)", "", text.lower())
    for n, w in enumerate("three four five six seven eight nine ten".split(), 3):
        t = re.sub(rf"\b{w}\b", str(n), t)
    return {stemmer.stem(w) for w in re.findall(r"[a-z0-9]+", t)
            if w not in STOPWORDS and (len(w) > 2 or any(c.isdigit() for c in w))}


def overlap(claim, other):
    a, b = words(claim), words(other)
    return len(a & b) / len(a) if a else 0.0


GENERIC = words("lok sabha rajya parliament bill pass vote amendment government law")


def same_subject(claim, other):
    if negated(claim) != negated(other):
        return False
    specific = words(claim) - GENERIC
    return not specific or len(specific & words(other)) / len(specific) >= 0.5


NEGATIONS = {"not", "no", "never", "denied", "denies", "deny", "without", "cannot", "didn't", "doesn't", "isn't", "wasn't", "dont", "doesnt", "didnt", "isnt", "wasnt", "cant",}


def negated(text):
    t = text.lower().replace("’", "'")
    return bool(set(re.findall(r"[a-z']+", t)) & NEGATIONS) or "n't" in t


def normalize_rating(text):
    t = (text or "").lower()
    if t.strip() == "altered":
        return "false"
    if any(k in t for k in FALSE_WORDS):
        return "false"
    if any(k in t for k in MIXED_WORDS):
        return "mixed"
    if any(k in t for k in TRUE_WORDS):
        return "true"
    return "unknown"

def fmt_date(iso):
    try:
        d = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return f"{d.day} {d:%B %Y}"
    except (AttributeError, ValueError):
        return "date unknown"

def about_media(claim, fc_claim):
    return bool((words(fc_claim) & MEDIA) - words(claim))


SPEECH = re.compile(r"\b(said|says|saying|stated|quoted|tweeted|wrote)\b", re.I)


def about_quote(claim, fc_claim):
    """True if the fact-check is about words someone said, but the user didn't ask about words."""
    has_quote = any(q in fc_claim for q in '"\u201c\u2018')
    return bool(has_quote and SPEECH.search(fc_claim) and not SPEECH.search(claim))


def summarize(matched):
    """Report only what fact-checkers said. No score, no guessing."""
    if not matched:
        return {"kind": "none", "label": "No fact-check found"}
    strong = [r for r in matched
              if r["rating"] in VALUE and not r["media"] and r["score"] == 1.0]
    if not strong:
        return {"kind": "similar", "label": "Similar fact-checks found. Read them to decide."}
    n = len(strong)
    counts = {k: sum(r["rating"] == k for r in strong) for k in VALUE}
    for k in ("false", "mixed", "true"):
        if counts[k] == n:
            plural = "match" if n == 1 else "matches"
            if k == "mixed":
                return {"kind": "mixed", "label": f"Fact-checkers rated a similar claim: Mixed ({n} of {n} {plural})"}
            return {"kind": k, "label": f"Fact-checkers rated a similar claim: {NAMES[k]} ({n} of {n} {plural})"}
    parts = ", ".join(f"{counts[k]} {NAMES[k]}" for k in ("false", "mixed", "true") if counts[k])
    return {"kind": "split", "label": f"Fact-checkers disagree on similar claims: {parts}"}

import json
from functools import lru_cache
from urllib.parse import urlencode
from urllib.request import Request, urlopen

SMALL = {"of", "the", "and", "for", "in", "on"}

@lru_cache(maxsize=500)
def full_name(short):
    query = urlencode({"action": "query", "list": "search", "srsearch": short, "srlimit": 10, "format": "json"})
    req = Request("https://en.wikipedia.org/w/api.php?" + query,
                  headers={"User-Agent": "Artless/1.0 (https://github.com/Gugyftft/Artless)"})
    with urlopen(req, timeout=2) as r:
        hits = json.load(r)["query"]["search"]
    for hit in hits:
        name = hit["title"].split(" (")[0]
        parts = re.findall(r"[A-Za-z0-9]+", name)
        for p in (parts, [w for w in parts if w.lower() not in SMALL]):
            if "".join(w[0] for w in p).upper() == short:
                return name
    return None

@lru_cache(maxsize=500)
def suggest(claim):
    query = urlencode({"action": "query", "list": "search", "srsearch": claim, "srinfo": "suggestion", "srlimit": 1, "format": "json"})
    req = Request("https://en.wikipedia.org/w/api.php?" + query,
                  headers={"User-Agent": "Artless/1.0 (https://github.com/Gugyftft/Artless)"})
    with urlopen(req, timeout=2) as r:
        s = json.load(r)["query"].get("searchinfo", {}).get("suggestion")
    return s if s and s.lower() != claim.lower() else None

def expand(claim):
    if claim.isupper():
        return claim
    for short in set(re.findall(r"\b[A-Z]{2,6}\b", claim)):
        try:
            name = full_name(short)
        except Exception:
            name = None
        if name:
            claim = re.sub(rf"\b{short}\b", name, claim)
    return claim

def score(claim, fc):
    s = overlap(claim, fc) if same_subject(claim, fc) and not about_quote(claim, fc) else 0.0
    words = [w for w in re.findall(r"[a-z0-9]+", claim.lower()) if w not in STOPWORDS]
    return min(s, 0.5) if len(words) < 2 else s

_cache = {}

def cached_search(q):
    key = q.lower().strip()
    hit = _cache.get(key)
    if hit and time.time() - hit[0] < 6 * 3600:
        return hit[1]
    res = list(search_smart(q))
    if len(_cache) > 2000:
        _cache.clear()
    _cache[key] = (time.time(), res)
    return res

def check(claim):
    seen, results = set(), []
    longer = expand(claim)
    found = list(cached_search(claim))
    if longer != claim:
        found += cached_search(longer)
    for c in found:
        for rev in c.get("claimReview", []):
            if not rev.get("url") or rev["url"] in seen:
                continue
            seen.add(rev["url"])
            results.append({
                "publisher": rev.get("publisher", {}).get("name") or rev.get("publisher", {}).get("site") or "Unknown",
                "rating": normalize_rating(rev.get("textualRating")),
                "raw": rev.get("textualRating"),
                "claim": c.get("text", ""),
                "score": max(score(claim, c.get("text", "")), score(longer, c.get("text", ""))),
                "url": rev["url"],
                "date": fmt_date(rev.get("reviewDate")),
                "media": about_media(claim, c.get("text", "")),
            })
    return sorted(results, key=lambda r: -r["score"])


if __name__ == "__main__":
    claim = input("Claim: ")
    results = check(claim)
    matched = [r for r in results if r["score"] >= 0.6]
    related = [r for r in results if r["score"] < 0.6][:3]
    print(f"\n{summarize(matched)['label']}")

    if not matched:
        print("Not finding one doesn't make a claim true or false.")
        print("Search the web yourself and compare sources. Don't rely only on this app.")

    print(f"\nMATCHING FACT-CHECKS ({len(matched)})")
    for r in matched:
        print(f"  {r['publisher']} ({r['date']}): {r['rating']} (\"{r['raw']}\") {r['score']:.0%}")
        print(f"    {r['claim']}\n    {r['url']}")
    print(f"\nRELATED, not a match ({len(related)})")
    for r in related:
        print(f"  {r['score']:.0%} {r['publisher']}: {r['rating']} - {r['claim'][:90]}")