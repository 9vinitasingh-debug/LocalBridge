import httpx
from typing import List, Optional, Dict, Any

HF_API = "https://huggingface.co/api"


async def search_models(
    query: Optional[str] = None,
    task: Optional[str] = None,
    limit: int = 20,
) -> List[Dict[str, Any]]:
    params: Dict[str, Any] = {"limit": limit, "full": "false"}
    if query:
        params["search"] = query
    if task:
        params["task"] = task

    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.get(f"{HF_API}/models", params=params)
        resp.raise_for_status()
        return resp.json()


async def get_model_info(repo_id: str) -> Dict[str, Any]:
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.get(f"{HF_API}/models/{repo_id}")
        resp.raise_for_status()
        return resp.json()


async def get_model_files(repo_id: str) -> List[Dict[str, Any]]:
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.get(f"{HF_API}/models/{repo_id}")
        resp.raise_for_status()
        data = resp.json()
        return data.get("siblings", [])

