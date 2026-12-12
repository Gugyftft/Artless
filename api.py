from verdict import check, summarize
import threading
import time
from collections import deque

import requests

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, JSONResponse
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
        if sum(who == ip for _, who in hits) >= 10:
            return False
        hits.append((now, ip))
        return True


@app.get("/")
def home():
    return FileResponse("index.html")


@app.get("/check")
def check_claim(request: Request, claim: str = Query(max_length=300)):
    ip = request.headers.get("x-forwarded-for", request.client.host).split(",")[0].strip()
    if not allow(ip):
        raise HTTPException(429)
    try:
        results = check(" ".join(claim.split()))
    except requests.RequestException:
        return JSONResponse(
            {"error": "The fact-check service isn't answering right now. Please try again later."},
            status_code=503,
        )
    matched = [r for r in results if r["score"] >= 0.6]
    order = {"true": 0, "mixed": 1, "false": 2}
    matched.sort(key=lambda r: (r["score"] < 1.0, order.get(r["rating"], 3), -r["score"]))
    related = [r for r in results if r["score"] < 0.6][:3]
    return {**summarize(matched), "matched": matched, "related": related}