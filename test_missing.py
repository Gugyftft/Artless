import verdict

verdict.search_smart = lambda claim: [{
    "text": "x",
    "claimReview": [
        {"url": "http://a.com", "textualRating": "False", "publisher": {"site": "a.com"}},
        {"url": "http://b.com", "textualRating": "False"},
        {"textualRating": "False", "publisher": {"name": "No link"}},
    ],
}]

for r in verdict.check("x"):
    print(r["publisher"], r["url"])