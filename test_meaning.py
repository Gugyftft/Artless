import csv

from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer("all-MiniLM-L6-v2")
rows = list(csv.DictReader(open("pairs.csv", encoding="utf-8")))

for r in rows:
    a, b = model.encode([r["claim"], r["factcheck"]])
    r["score"] = float(util.cos_sim(a, b))

for r in sorted(rows, key=lambda r: -r["score"]):
    print(f"{r['score']:.2f}  same={r['same']:3}  {r['factcheck'][:70]}")

lowest_yes = min(r["score"] for r in rows if r["same"] == "yes")
bad = [r for r in rows if r["same"] == "no" and r["score"] >= lowest_yes]
total_no = sum(r["same"] == "no" for r in rows)
print(f"\nLowest 'yes' score: {lowest_yes:.2f}")
print(f"'no' pairs scoring at or above it: {len(bad)} of {total_no}")
