import csv, re, subprocess, sys

PAT = re.compile(r"(\d+)\s*/\s*100\s*-\s*(.+)")

def run(claim):
    p = subprocess.run([sys.executable, "-X", "utf8", "verdict.py"], input=claim + "\n",
                       capture_output=True, text=True, encoding="utf-8", timeout=120)
    m = PAT.search(p.stdout)
    if not m:
        return None, "NO OUTPUT", p.stdout[-200:] + p.stderr[-200:]
    return int(m.group(1)), m.group(2).strip(), ""

def bucket(score):
    return "fake" if score < 50 else "true" if score > 50 else "cant_say"

rows = list(csv.DictReader(open("testset.csv", encoding="utf-8")))
out = []
for r in rows:
    score, label, err = run(r["claim"])
    got = bucket(score) if score is not None else "error"
    ok = "yes" if got == r["expected"] else "no"
    print(f"{ok:3} exp={r['expected']:8} got={got:8} {score} | {r['claim'][:55]}")
    out.append({**r, "score": score, "label": label, "got": got, "correct": ok, "err": err})

with open("results.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader(); w.writerows(out)

n = len(out); c = sum(o["correct"] == "yes" for o in out)
print(f"\n{c}/{n} correct ({100*c//n}%). Saved results.csv")
