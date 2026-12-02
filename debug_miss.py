from factcheck import search_factchecks

TESTS = {
    "Bhagwant Mann": ["Bhagwant Mann was drunk and fell on stairs in a video",
                      "Bhagwant Mann drunk", "Bhagwant Mann stairs"],
    "Nitin Nabin": ["BJP chief Nitin Nabin said China forced India to invite Pakistan to the SCO summit",
                    "Nitin Nabin China Pakistan SCO", "Nitin Nabin"],
    "Molestation clip": ["A viral clip shows a woman framing a man in a molestation case",
                         "woman molestation case clip movie", "molestation case viral video"],
}

for name, queries in TESTS.items():
    print(f"\n=== {name} ===")
    for q in queries:
        claims = search_factchecks(q)
        print(f"\nQUERY: {q}  ->  {len(claims)} results")
        for c in claims[:5]:
            rev = c.get("claimReview", [{}])[0]
            print(f"  {rev.get('publisher', {}).get('name')}: {rev.get('textualRating')} | {c.get('text', '')[:90]}")