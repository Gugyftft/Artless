import json
from pathlib import Path
from urllib.parse import urlparse

with open(Path(__file__).parent / "tiers.json", encoding="utf-8") as f:
    TIERS = json.load(f)


def host(url):
    h = urlparse(url).netloc.lower()
    return h[4:] if h.startswith("www.") else h


def get_tier(domain_url):
    entry = TIERS.get(host(domain_url))
    return entry["tier"] if entry else "C"