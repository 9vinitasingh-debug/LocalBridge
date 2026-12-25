import os
import aiofiles
import httpx
from typing import Callable
from database import SessionLocal, Model


MODELS_DIR = os.getenv("MODELS_DIR", "./models")
os.makedirs(MODELS_DIR, exist_ok=True)


async def download_file(
    url: str,
    dest: str,
    model_id: int,
    progress_cb: Callable[[int], None] = None,
):
    db = SessionLocal()
    try:
        m = db.query(Model).filter(Model.id == model_id).first()
        if not m:
            return
        m.status = "downloading"
        db.commit()

        async with httpx.AsyncClient(timeout=None) as client:
            async with client.stream("GET", url) as resp:
                resp.raise_for_status()
                total = int(resp.headers.get("content-length", "0"))
                downloaded = 0
                async with aiofiles.open(dest, "wb") as f:
                    async for chunk in resp.aiter_bytes():
                        await f.write(chunk)
                        downloaded += len(chunk)
                        if total and progress_cb:
                            prog = int(downloaded / total * 100)
                            progress_cb(prog)

        m = db.query(Model).filter(Model.id == model_id).first()
        if m:
            m.status = "ready"
            m.local_path = dest
            m.size_bytes = os.path.getsize(dest)
            m.progress = 100
            db.commit()
    except Exception as e:
        m = db.query(Model).filter(Model.id == model_id).first()
        if m:
            m.status = "error"
            db.commit()
    finally:
        db.close()

