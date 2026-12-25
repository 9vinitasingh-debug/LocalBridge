from typing import Optional
from database import SessionLocal, Model
import httpx


def _resolve_model(model_name: str):
    db = SessionLocal()
    try:
        return db.query(Model).filter(Model.name == model_name).first()
    finally:
        db.close()


def _has_image_input(contents: list) -> bool:
    for c in contents:
        parts = c.get("parts", [])
        for p in parts:
            if p.get("inline_data") or p.get("image"):
                return True
    return False


async def forward_generate_content(
    model_name: str,
    contents: list,
    generation_config: Optional[dict] = None,
):
    model = _resolve_model(model_name)
    if not model:
        raise ValueError(f"Model '{model_name}' not found or not serving")

    if _has_image_input(contents) and not model.supports_image:
        raise ValueError(
            f'Cannot read "image.png" (this model does not support image input). '
            f"Model '{model.name}' is a {model.model_type} model and only accepts text."
        )

    port = model.port
    if not port:
        raise ValueError(f"Model '{model_name}' is not currently serving")

    prompt_parts = []
    for c in contents:
        parts = c.get("parts", [])
        for p in parts:
            if p.get("text"):
                prompt_parts.append(p["text"])

    prompt = "\n".join(prompt_parts)

    url = f"http://127.0.0.1:{port}/completion"
    payload = {
        "prompt": prompt,
        "temperature": (generation_config or {}).get("temperature", 0.7),
        "n_predict": (generation_config or {}).get("max_output_tokens", 512),
        "stream": False,
    }

    async with httpx.AsyncClient(timeout=None) as client:
        resp = await client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()

    content = data.get("content", "") if isinstance(data, dict) else str(data)

    return {
        "candidates": [
            {
                "content": {
                    "parts": [{"text": content}],
                    "role": "model",
                },
                "finishReason": "STOP",
            }
        ],
        "model": model.name,
    }


async def list_gemini_models(db):
    models = db.query(Model).filter(Model.status == "serving").all()
    return [
        {
            "name": f"models/{m.name}",
            "displayName": m.name,
        }
        for m in models
    ]

