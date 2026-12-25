from typing import Optional
from database import SessionLocal, Model
from server_manager import _active_servers
import httpx
import asyncio


def _has_image_input(messages: list) -> bool:
    for m in messages:
        content = m.get("content")
        if isinstance(content, list):
            for item in content:
                if item.get("type") == "image_url":
                    return True
        elif isinstance(content, str) and "image.png" in content:
            return True
    return False


async def forward_openai_chat(
    model_name: str,
    messages: list,
    temperature: float = 0.7,
    max_tokens: Optional[int] = None,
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

    url = f"http://127.0.0.1:{port}/v1/chat/completions"
    payload = {
        "model": model.name,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": stream,
    }

    async with httpx.AsyncClient(timeout=None) as client:
        resp = await client.post(url, json=payload)
        resp.raise_for_status()
        return resp.json()


async def forward_openai_completion(
    model_name: str,
    prompt: str,
    temperature: float = 0.7,
    max_tokens: Optional[int] = None,
    stream: bool = False,
):
    model = _resolve_model(model_name)
    if not model:
        raise ValueError(f"Model '{model_name}' not found or not serving")

    port = model.port
    if not port:
        raise ValueError(f"Model '{model_name}' is not currently serving")

    url = f"http://127.0.0.1:{port}/completion"
    payload = {
        "prompt": prompt,
        "temperature": temperature,
        "n_predict": max_tokens or 512,
        "stream": stream,
    }

    async with httpx.AsyncClient(timeout=None) as client:
        resp = await client.post(url, json=payload)
        resp.raise_for_status()
        return resp.json()


async def list_openai_models(db):
    models = db.query(Model).filter(Model.status == "serving").all()
    return [
        {
            "id": m.name,
            "object": "model",
            "owned_by": "local-bridge",
        }
        for m in models
    ]


def _resolve_model(model_name: str):
    db = SessionLocal()
    try:
        return db.query(Model).filter(Model.name == model_name).first()
    finally:
        db.close()

