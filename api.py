import threading
import time
from collections import deque
from functools import lru_cache

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from verdict import check, summarize

app = FastAPI()
app.mount("/fonts", StaticFiles(directory="fonts"), name="fonts")

hits = deque()
lock = threading.Lock()


def allow(ip):
    with lock:
        now = time.time()
        while hits and now - hits[0][0] > 60:
            hits.popleft()
        if len(hits) >= 60 or sum(who == ip for _, who in hits) >= 10:
            return False
        hits.append((now, ip))
        return True


@lru_cache(maxsize=500)
def cached_check(claim):
    return check(claim)


@app.get("/")
def home():
    return FileResponse("index.html")


@app.get("/check")
def check_claim(request: Request, claim: str = Query(max_length=300)):
    ip = request.headers.get("x-forwarded-for", request.client.host).split(",")[0].strip()
    if not allow(ip):
        raise HTTPException(429)
    results = cached_check(" ".join(claim.lower().split()))
    matched = [r for r in results if r["score"] >= 0.6]
    related = [r for r in results if r["score"] < 0.6][:3]
    score, label = summarize(matched)
    return {"score": score, "label": label, "matched": matched, "related": related}