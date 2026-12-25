import os
from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional

from database import init_db, get_db, Model
from hf_client import search_models, get_model_info, get_model_files
from downloader import download_file
from server_manager import (
    start_llama_server,
    stop_llama_server,
    find_free_port,
    is_llama_server_available,
    _active_servers,
)
from openai_adapter import (
    forward_openai_chat,
    forward_openai_completion,
    list_openai_models,
)
from anthropic_adapter import (
    forward_anthropic_messages,
    list_anthropic_models,
)
from gemini_adapter import (
    forward_generate_content,
    list_gemini_models,
)
from schemas import (
    ModelSearch,
    ModelInstall,
    ModelOut,
    ServeRequest,
    ChatCompletionRequest,
    CompletionRequest,
    AnthropicMessagesRequest,
    GeminiGenerateContentRequest,
)

app = FastAPI(title="local-bridge - Local LLM/Diffusion Ecosystem")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODELS_DIR = os.getenv("MODELS_DIR", "./models")
os.makedirs(MODELS_DIR, exist_ok=True)

init_db()


@app.on_event("startup")
def startup():
    init_db()


@app.get("/")
def root():
    return {
        "service": "local-bridge",
        "version": "0.1.0",
        "llama_server_available": is_llama_server_available(),
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/models/search")
async def search(payload: ModelSearch):
    results = await search_models(query=payload.query, task=payload.task, limit=payload.limit)
    return [
        {
            "id": r.get("id"),
            "name": r.get("id", "").split("/")[-1],
            "repo_id": r.get("id"),
            "task": r.get("pipeline_tag"),
            "downloads": r.get("downloads"),
            "likes": r.get("likes"),
        }
        for r in results
    ]


@app.get("/models/{repo_id}/info")
async def model_info(repo_id: str):
    return await get_model_info(repo_id)


@app.get("/models/{repo_id}/files")
async def model_files(repo_id: str):
    return await get_model_files(repo_id)


@app.post("/models/install", response_model=ModelOut)
async def install_model(
    payload: ModelInstall,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    supports_image = payload.model_type == "diffusion"
    model = Model(
        name=payload.name,
        source=payload.source,
        repo_id=payload.repo_id,
        download_url=payload.download_url,
        model_type=payload.model_type,
        supports_image=supports_image,
        status="pending",
    )
    db.add(model)
    db.commit()
    db.refresh(model)

    def progress_cb(prog: int):
        m = db.query(Model).filter(Model.id == model.id).first()
        if m:
            m.progress = prog
            db.commit()

    if payload.source == "hf":
        fname = payload.filename or "model.bin"
        url = f"https://huggingface.co/{payload.repo_id}/resolve/main/{fname}"
        dest = os.path.join(MODELS_DIR, f"{model.id}_{fname}")
        background_tasks.add_task(download_file, url, dest, model.id, progress_cb)
    elif payload.source in ("url", "custom"):
        fname = (payload.download_url or "").split("/")[-1] or f"model_{model.id}"
        dest = os.path.join(MODELS_DIR, f"{model.id}_{fname}")
        background_tasks.add_task(download_file, payload.download_url, dest, model.id, progress_cb)

    return model


@app.get("/library", response_model=List[ModelOut])
def list_library(db: Session = Depends(get_db)):
    return db.query(Model).all()


@app.get("/library/{model_id}", response_model=ModelOut)
def get_library_item(model_id: int, db: Session = Depends(get_db)):
    m = db.query(Model).filter(Model.id == model_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Model not found")
    return m


@app.delete("/library/{model_id}")
def delete_model(model_id: int, db: Session = Depends(get_db)):
    m = db.query(Model).filter(Model.id == model_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Model not found")
    stop_llama_server(model_id)
    if m.local_path and os.path.exists(m.local_path):
        os.remove(m.local_path)
    db.delete(m)
    db.commit()
    return {"ok": True}


@app.post("/library/{model_id}/serve")
def serve_model(model_id: int, req: ServeRequest, db: Session = Depends(get_db)):
    m = db.query(Model).filter(Model.id == model_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Model not found")
    if m.status != "ready":
        raise HTTPException(status_code=400, detail="Model not ready")

    if not is_llama_server_available():
        raise HTTPException(
            status_code=503,
            detail="llama.cpp server binary not found. Set LLAMA_SERVER_BIN env var.",
        )

    port = req.port or find_free_port()
    proc = start_llama_server(
        model_id=model_id,
        model_path=m.local_path,
        port=port,
        ctx_size=req.ctx_size,
        n_gpu_layers=req.n_gpu_layers,
    )
    db.commit()
    return {
        "model_id": model_id,
        "name": m.name,
        "port": port,
        "pid": proc.pid,
        "status": "serving",
    }


@app.post("/library/{model_id}/stop")
def stop_model(model_id: int, db: Session = Depends(get_db)):
    m = db.query(Model).filter(Model.id == model_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Model not found")
    ok = stop_llama_server(model_id)
    return {"ok": ok, "model_id": model_id}


@app.get("/servers")
def list_servers(db: Session = Depends(get_db)):
    result = []
    for model_id, proc in _active_servers.items():
        m = db.query(Model).filter(Model.id == model_id).first()
        result.append({
            "model_id": model_id,
            "name": m.name if m else str(model_id),
            "pid": proc.pid,
            "poll": proc.poll(),
        })
    return result


@app.get("/v1/models")
async def openai_models(db: Session = Depends(get_db)):
    return {"object": "list", "data": await list_openai_models(db)}


@app.post("/v1/chat/completions")
async def openai_chat(req: ChatCompletionRequest):
    return await forward_openai_chat(
        model_name=req.model,
        messages=[m.dict() for m in req.messages],
        temperature=req.temperature,
        max_tokens=req.max_tokens,
        stream=req.stream,
    )


@app.post("/v1/completions")
async def openai_completion(req: CompletionRequest):
    return await forward_openai_completion(
        model_name=req.model,
        prompt=req.prompt,
        temperature=req.temperature,
        max_tokens=req.max_tokens,
        stream=req.stream,
    )


@app.get("/v1/models")
async def anthropic_models(db: Session = Depends(get_db)):
    return {"data": await list_anthropic_models(db)}


@app.post("/v1/messages")
async def anthropic_messages(req: AnthropicMessagesRequest):
    return await forward_anthropic_messages(
        model_name=req.model,
        messages=[m.dict() for m in req.messages],
        max_tokens=req.max_tokens,
        temperature=req.temperature,
        stream=req.stream or False,
    )


@app.post("/v1beta/models/{model_name}:generateContent")
async def gemini_generate_content(model_name: str, req: GeminiGenerateContentRequest):
    return await forward_generate_content(
        model_name=model_name,
        contents=req.contents,
        generation_config=req.generationConfig,
    )

