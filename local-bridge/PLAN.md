# local-bridge - Multi-Provider Local LLM/Diffusion Ecosystem

## Vision
Open-source desktop app (Electron + Python backend) that runs local llama.cpp models and exposes OpenAI, Anthropic, Gemini, and OpenRouter-compatible APIs. No terminal — a single EXE/app for Linux, Windows 10, and macOS. Tools like Codex, Claude Code, and Gemini CLI connect via custom base URL.

## Core Capability: Multi-Protocol Gateway
| Provider | Endpoints | CLI Tools |
|----------|-----------|-----------|
| OpenAI | `/v1/chat/completions`, `/v1/completions`, `/v1/models` | Codex, OpenRouter clients |
| Anthropic | `/v1/messages`, `/v1/models` | Claude Code |
| Google Gemini | `/v1beta/models/{model}:generateContent` | Gemini CLI |
| OpenRouter | OpenAI-compatible base URL | OpenRouter SDK/clients |

## Packaging (No Terminal)
- **Frontend**: React + Electron — the user-facing desktop app
- **Backend**: Python FastAPI — runs as a bundled child process, invisible to user
- **Inference**: llama.cpp server binary — bundled, started/stopped per model
- **Distributables**:
  - Windows: `.exe` + installer (Windows 10+)
  - macOS: `.app` + `.dmg` (Apple Silicon + Intel)
  - Linux: `.AppImage` + `.deb` (Ubuntu/Debian, etc.)

## Tech Stack
- **Frontend**: React, Electron, electron-builder
- **Backend**: Python FastAPI, PyInstaller or embedded Python in Electron
- **Database**: SQLite (model catalog)
- **Inference**: llama.cpp server (C++ binary, one subprocess per model)
- **License**: MIT (open source)

## Directory Structure
```
local-bridge/
├── PLAN.md
├── LICENSE
├── README.md
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── hf_client.py
│   │   ├── downloader.py
│   │   ├── server_manager.py   # llama.cpp subprocess control
│   │   ├── schemas.py
│   │   ├── openai_adapter.py
│   │   ├── anthropic_adapter.py
│   │   ├── gemini_adapter.py
│   │   └── router.py
│   ├── requirements.txt
│   └── models/                 # downloaded GGUF/safetensors
├── frontend/
│   ├── src/                    # React UI
│   ├── electron/               # Electron main process
│   ├── package.json
│   └── electron-builder.json   # cross-platform packaging config
└── docker/
```

## Database Schema (SQLite)
`models`:
- id, name (local alias), source, repo_id, filename, download_url
- model_type (llm|diffusion), local_path, size_bytes
- status (pending|downloading|ready|serving|stopped|error)
- progress, port, pid, created_at

`provider_aliases`:
- local_model_name → provider_model_name

## API Endpoints
**OpenAI**: `GET /v1/models`, `POST /v1/chat/completions`, `POST /v1/completions`
**Anthropic**: `GET /v1/models`, `POST /v1/messages`
**Gemini**: `POST /v1beta/models/{model}:generateContent` (+ stream)
**Management**: `POST /models/install`, `GET /library`, `POST /library/{id}/serve`, `POST /library/{id}/stop`, `DELETE /library/{id}`

## How Tools Connect
Set custom base URL to `http://localhost:8000`:
- Codex: `CODEX_API_BASE=http://localhost:8000/v1`
- Claude Code: `ANTHROPIC_BASE_URL=http://localhost:8000`
- Gemini CLI: point to `/v1beta`

## Phases
1. **Backend Phase 1**: HF search/download, SQLite library, FastAPI server
2. **Backend Phase 2**: llama.cpp server subprocess management (start/stop per model)
3. **Backend Phase 3**: OpenAI + Anthropic + Gemini protocol adapters
4. **Frontend Phase 1**: React + Electron UI (browse, install, serve, remove models)
5. **Frontend Phase 2**: electron-builder cross-platform packaging (exe, dmg, AppImage)
6. **Phase 5**: Diffusion model support

## Immediate Next Step
Implement backend Phase 1 + add LICENSE + README for open-source release.

