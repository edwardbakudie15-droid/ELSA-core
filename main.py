
from fastapi import FastAPI
from datetime import datetime, timezone

app = FastAPI(
    title="ELSA Core",
    version="0.1.0"
)

@app.get("/")
def home():
    return {
        "assistant": "ELSA",
        "status": "online",
        "message": "Your intelligence system is awakening."
    }

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "time": datetime.now(timezone.utc).isoformat()
    }

@app.get("/identity")
def identity():
    return {
        "name": "ELSA",
        "role": "Personal AI Assistant",
        "voice_first": True,
        "multi_device": True,
        "autonomy": "approval_for_sensitive_actions"
    }
