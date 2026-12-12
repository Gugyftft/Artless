"""Runs every claim in claims.txt. Each line:  claim | expected
expected is one of: false, true, mixed, none"""
import time
from verdict import check, summarize

right = missed = wrong = 0
with open("claims.txt", encoding="utf-8-sig") as f:
    lines = [l.strip() for l in f if l.strip()]

for n, line in enumerate(lines, 1):
    claim, _, expected = (p.strip() for p in line.rpartition("|"))
    expected = expected.lower()
    if not claim or expected not in ("false", "true", "mixed", "none"):
        print(f"{n}. SKIPPED, bad line: {line}")
        continue
    try:
        matched = [r for r in check(claim) if r["score"] >= 0.6]
    except Exception as e:
        print(f"{n}. ERROR {claim}: {type(e).__name__}")
        continue
    got = summarize(matched)["kind"]
    if got == expected:
        mark, right = "RIGHT", right + 1
    elif got in ("false", "true", "mixed"):
        mark, wrong = "WRONG", wrong + 1
    else:
        mark, missed = "MISSED", missed + 1
    print(f"{n}. {mark}: {claim} (expected {expected}, got {got})")
    for r in matched:
        print(f"      {r['score']:.0%} {r['rating']} (\"{r['raw']}\"): {r['claim'][:80]}")
    time.sleep(6)  # stay under Google's per-minute limit

print(f"\nRIGHT {right}   MISSED {missed}   WRONG {wrong}")