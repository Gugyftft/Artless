import csv

from verdict import check

for row in csv.DictReader(open("results.csv", encoding="utf-8")):
    if row["correct"] == "yes":
        continue
    print(f"\nCLAIM: {row['claim']}")
    results = check(row["claim"])
    if not results:
        print("  NOTHING FOUND")
    for r in results[:5]:
        print(f"  {r['score']:.0%} media={r['media']} {r['publisher']}: {r['rating']} ({r['raw']})")
        print(f"     {r['claim']}")