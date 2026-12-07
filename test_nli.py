import csv

from sentence_transformers import CrossEncoder

model = CrossEncoder("cross-encoder/nli-deberta-v3-small")
labels = {v.lower(): k for k, v in model.model.config.id2label.items()}
rows = list(csv.DictReader(open("pairs.csv", encoding="utf-8")))

probs = model.predict([(r["factcheck"], r["claim"]) for r in rows], apply_softmax=True)
for r, p in zip(rows, probs):
    r["score"] = float(p[labels["entailment"]])

for r in sorted(rows, key=lambda r: -r["score"]):
    print(f"{r['score']:.2f}  same={r['same']:3}  {r['factcheck'][:70]}")

lowest_yes = min(r["score"] for r in rows if r["same"] == "yes")
bad = sum(r["same"] == "no" and r["score"] >= lowest_yes for r in rows)
total_no = sum(r["same"] == "no" for r in rows)
print(f"\nLowest 'yes' score: {lowest_yes:.2f}")
print(f"'no' pairs scoring at or above it: {bad} of {total_no}")