from nltk.stem import PorterStemmer
import re
from factcheck import search_smart
from preprocess import clean_text

from datetime import datetime

stemmer = PorterStemmer()

FALSE_WORDS = ("false", "fake", "incorrect", "pants on fire", "no evidence",
               "not true", "not accurate", "do not", "does not",
               "untrue", "inaccurate", "not correct")
MIXED_WORDS = ("misleading", "missing context", "mixture", "partly",
               "unproven", "satire", "mostly", "half")
TRUE_WORDS = ("true", "correct", "accurate")
MEDIA = {"video", "photo", "imag", "clip", "viral", "screenshot",
         "post", "messag", "graphic"}
VALUE = {"true": 100, "mixed": 50, "false": 0}


def words(text):
    return {stemmer.stem(w) for w in clean_text(text).split()}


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


def summarize(matched):
    scored = [r for r in matched if r["rating"] in VALUE]
    if not scored:
        return 50, "Can't say"
    about_claim = [r for r in scored if not r["media"]]
    if not about_claim:
        return 50, f"Can't say ({len(scored)} fact-check(s), all about a viral post)"
    scored = [r for r in about_claim if r["score"] == 1.0]
    if not scored:
        return 50, "Similar fact-checks found:"
    total = sum(r["score"] for r in scored)
    score = round(sum(VALUE[r["rating"]] * r["score"] for r in scored) / total)
    if score < 50:
        return score, "Likely Fake"
    if score > 50:
        return score, "Likely True"
    return score, "Can't say"

def check(claim):
    seen, results = set(), []
    for c in search_smart(claim):
        for rev in c.get("claimReview", []):
            if not rev.get("url") or rev["url"] in seen:
                continue
            seen.add(rev["url"])
            results.append({
                "publisher": rev.get("publisher", {}).get("name") or rev.get("publisher", {}).get("site") or "Unknown",
                "rating": normalize_rating(rev.get("textualRating")),
                "raw": rev.get("textualRating"),
                "claim": c.get("text", ""),
                "score": overlap(claim, c.get("text", "")) if same_subject(claim, c.get("text", "")) else 0.0,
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
    score, label = summarize(matched)
    print(f"\n{score} / 100 - {label}")
    
    if not matched:
        print("0 fact-checks matched. Not finding one doesn't make a claim true or false.")
        print("Search the web yourself and compare sources. Don't rely only on this app.")

    print(f"\nMATCHING FACT-CHECKS ({len(matched)})")
    for r in matched:
        print(f"  {r['publisher']} ({r['date']}): {r['rating']} (\"{r['raw']}\") {r['score']:.0%}")
        print(f"    {r['claim']}\n    {r['url']}")
    print(f"\nRELATED, not a match ({len(related)})")
    for r in related:
        print(f"  {r['score']:.0%} {r['publisher']}: {r['rating']} - {r['claim'][:90]}")