from fastapi import FastAPI

app = FastAPI(title="Artless")

@app.get("/health")
def health():
    return {"status": "ok", "app": "Artless"}