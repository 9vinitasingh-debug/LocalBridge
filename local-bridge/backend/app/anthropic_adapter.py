from typing import Optional
from database import SessionLocal, Model
import httpx


def _resolve_model(model_name: str):
    db = SessionLocal()
    try:
        return db.query(Model).filter(Model.name == model_name).first()
    finally:
        db.close()


def _has_image_input(messages: list) -> bool:
    for m in messages:
        content = m.get("content")
        if isinstance(content, list):
            for item in content:
                if item.get("type") == "image":
                    return True
        elif isinstance(content, str) and "image.png" in content:
            return True
    return False


async def forward_anthropic_messages(
    model_name: str,
    messages: list,
    max_tokens: int,
    temperature: Optional[float] = 0.7,
    stream: bool = False,
):
    model = _resolve_model(model_name)
    if not model:
        raise ValueError(f"Model '{model_name}' not found or not serving")

    if _has_image_input(messages) and not model.supports_image:
        raise ValueError(
            f'Cannot read "image.png" (this model does not support image input). '
            f"Model '{model.name}' is a {model.model_type} model and only accepts text."
        )

    port = model.port
    if not port:
        raise ValueError(f"Model '{model_name}' is not currently serving")

    system = ""
    user_messages = []
    for m in messages:
        if m.get("role") == "system":
            system = m.get("content", "")
        else:
            user_messages.append(m)

    url = f"http://127.0.0.1:{port}/v1/chat/completions"
    payload = {
        "model": model.name,
        "messages": user_messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": stream,
    }
    if system:
        payload["messages"].insert(0, {"role": "system", "content": system})

    async with httpx.AsyncClient(timeout=None) as client:
        resp = await client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()

    content = ""
    if data.get("choices"):
        content = data["choices"][0].get("message", {}).get("content", "")

    return {
        "id": f"msg_{model.name}",
        "type": "message",
        "role": "assistant",
        "content": [{"type": "text", "text": content}],
        "model": model.name,
        "stop_reason": "end_turn",
    }


async def list_anthropic_models(db):
    models = db.query(Model).filter(Model.status == "serving").all()
    return [
        {
            "id": m.name,
            "type": "model",
        }
        for m in models
    ]

