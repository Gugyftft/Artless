from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from verdict import check, summarize

app = FastAPI()
app.mount("/fonts", StaticFiles(directory="fonts"), name="fonts")


@app.get("/")
def home():
    return FileResponse("index.html")


@app.get("/check")
def check_claim(claim: str):
    results = check(claim)
    matched = [r for r in results if r["score"] >= 0.6]
    related = [r for r in results if r["score"] < 0.6][:3]
    score, label = summarize(matched)
    return {"score": score, "label": label, "matched": matched, "related": related}