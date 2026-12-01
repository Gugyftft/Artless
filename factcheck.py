import os

import requests
from dotenv import load_dotenv

load_dotenv()
KEY = os.getenv("FACTCHECK_API_KEY")


def search_factchecks(query, lang="en"):
    r = requests.get(
        "https://factchecktools.googleapis.com/v1alpha1/claims:search",
        params={"query": query, "languageCode": lang, "key": KEY, "pageSize": 10},
        timeout=15,
    )
    r.raise_for_status()
    return r.json().get("claims", [])


if __name__ == "__main__":
    q = input("Claim: ")
    claims = search_factchecks(q)
    if not claims:
        print("No fact-checks found.")
    for c in claims:
        for rev in c.get("claimReview", []):
            print(f"{rev['publisher']['name']}: {rev.get('textualRating')}")
            print(f"  Claim: {c.get('text')}")
            print(f"  {rev['url']}\n")