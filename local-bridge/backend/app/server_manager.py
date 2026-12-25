import os
import subprocess
import socket
import signal
import platform
from typing import Optional, Dict
from database import SessionLocal, Model


LLAMA_SERVER_BIN = os.getenv(
    "LLAMA_SERVER_BIN",
    "./llama.cpp/llama-server",
)

_active_servers: Dict[int, subprocess.Popen] = {}


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def is_llama_server_available() -> bool:
    return os.path.exists(LLAMA_SERVER_BIN)


def start_llama_server(
    model_id: int,
    model_path: str,
    port: int,
    ctx_size: int = 4096,
    n_gpu_layers: int = 0,
) -> subprocess.Popen:
    cmd = [
        LLAMA_SERVER_BIN,
        "--model", model_path,
        "--host", "127.0.0.1",
        "--port", str(port),
        "--ctx-size", str(ctx_size),
        "--n-gpu-layers", str(n_gpu_layers),
    ]

    if platform.system() == "Windows":
        creationflags = subprocess.CREATE_NEW_PROCESS_GROUP
        proc = subprocess.Popen(cmd, creationflags=creationflags)
    else:
        proc = subprocess.Popen(cmd, preexec_fn=os.setsid)

    _active_servers[model_id] = proc

    db = SessionLocal()
    try:
        m = db.query(Model).filter(Model.id == model_id).first()
        if m:
            m.status = "serving"
            m.port = port
            m.pid = proc.pid
            db.commit()
    finally:
        db.close()

    return proc


def stop_llama_server(model_id: int) -> bool:
    proc = _active_servers.get(model_id)
    if not proc:
        db = SessionLocal()
        try:
            m = db.query(Model).filter(Model.id == model_id).first()
            if m:
                m.status = "stopped"
                m.port = None
                m.pid = None
                db.commit()
        finally:
            db.close()
        return False

    try:
        if platform.system() == "Windows":
            proc.send_signal(signal.CTRL_BREAK_EVENT)
        else:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        proc.wait(timeout=10)
    except Exception:
        proc.kill()

    _active_servers.pop(model_id, None)

    db = SessionLocal()
    try:
        m = db.query(Model).filter(Model.id == model_id).first()
        if m:
            m.status = "stopped"
            m.port = None
            m.pid = None
            db.commit()
    finally:
        db.close()

    return True


def get_server_status(model_id: int) -> Optional[dict]:
    proc = _active_servers.get(model_id)
    if proc is None:
        return None
    return {
        "model_id": model_id,
        "pid": proc.pid,
        "poll": proc.poll(),
    }

