
import os
import json
import urllib.request
import urllib.error
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

app = FastAPI(title="ELSA AI", version="3.0")

SYSTEM_PROMPT = """
You are ELSA, an intelligent personal AI assistant.
Be friendly, clear, patient and helpful.
Teach difficult subjects and solve mathematics and physics.
Help with research, programming and planning.
Never pretend to have performed an action you did not perform.
Ask permission before sensitive actions.
Protect private information.
"""

class ChatRequest(BaseModel):
    message: str
    history: list = Field(default_factory=list)


# ELSA INTERFACE
@app.get("/")
def home():
    return FileResponse("index.html")


# SERVER STATUS
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "time": datetime.now(timezone.utc).isoformat()
    }


# ELSA IDENTITY
@app.get("/identity")
def identity():
    return {
        "name": "ELSA",
        "role": "Personal AI Assistant",
        "voice_first": True,
        "text_available": True,
        "multi_device": True
    }


# ELSA INTELLIGENCE
@app.post("/chat")
def chat(request: ChatRequest):

    token = os.getenv("CLOUDFLARE_API_TOKEN")
    account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")

    if not token or not account_id:
        raise HTTPException(
            status_code=503,
            detail="Cloudflare credentials are missing."
        )

    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Please enter a message."
        )

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    for item in request.history[-10:]:
        if (
            isinstance(item, dict)
            and item.get("role") in ["user", "assistant"]
            and isinstance(item.get("content"), str)
        ):
            messages.append({
                "role": item["role"],
                "content": item["content"][:4000]
            })

    messages.append({
        "role": "user",
        "content": request.message[:4000]
    })

    url = (
        "https://api.cloudflare.com/client/v4/accounts/"
        + account_id
        + "/ai/run/@cf/meta/llama-3.1-8b-instruct"
    )

    payload = json.dumps({
        "messages": messages,
        "max_tokens": 700
    }).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            data = json.loads(
                response.read().decode("utf-8")
            )

        if not data.get("success"):
            raise HTTPException(
                status_code=502,
                detail="Cloudflare could not process the request."
            )

        answer = data.get("result", {}).get("response", "")

        if not answer:
            raise HTTPException(
                status_code=502,
                detail="Cloudflare returned an empty response."
            )

        return {
            "assistant": "ELSA",
            "response": answer,
            "status": "success"
        }

    except urllib.error.HTTPError as exc:
        error_body = exc.read().decode(
            "utf-8", errors="replace"
        )
        print(
            "CLOUDFLARE ERROR:",
            exc.code,
            error_body,
            flush=True
        )

        raise HTTPException(
            status_code=502,
            detail="Cloudflare AI request failed. Check Render logs."
        )

    except Exception as exc:
        print(
            "ELSA ERROR:",
            type(exc).__name__,
            str(exc),
            flush=True
        )

        raise HTTPException(
            status_code=502,
            detail="ELSA encountered a connection error."
        )
