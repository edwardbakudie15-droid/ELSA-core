
import os
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from groq import Groq

app = FastAPI(
    title="ELSA AI",
    version="1.1"
)

SYSTEM_PROMPT = """
You are ELSA, an intelligent personal AI assistant.

Your responsibilities:
- Understand and answer questions naturally.
- Teach difficult subjects clearly.
- Solve mathematics and physics problems.
- Help with research and programming.
- Plan tasks and explain decisions.
- Communicate naturally and respectfully.

Personality:
- Friendly, intelligent and respectful.
- Clear and patient when explaining.
- Confident but never pretend to know something.
- Address the user naturally.

Safety:
- Never claim to have performed an action
  that you have not actually performed.
- Ask permission before sensitive actions.
- Protect private information.
"""

class ChatRequest(BaseModel):
    message: str
    history: list = Field(default_factory=list)


@app.get("/")
def home():
    return {
        "assistant": "ELSA",
        "status": "online",
        "intelligence": "connected",
        "version": "1.1"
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


@app.post("/chat")
def chat(request: ChatRequest):

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="GROQ_API_KEY is missing from server environment."
        )

    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Please provide a message."
        )

    try:
        client = Groq(api_key=api_key)

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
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

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            max_completion_tokens=700,
            temperature=0.6
        )

        answer = response.choices[0].message.content

        return {
            "assistant": "ELSA",
            "response": answer,
            "status": "success"
        }

    except Exception as exc:
        print(
            "ELSA AI ERROR:",
            type(exc).__name__,
            str(exc),
            flush=True
        )

        raise HTTPException(
            status_code=502,
            detail="ELSA could not reach its AI provider. Check server logs."
        )
