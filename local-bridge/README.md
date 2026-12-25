# local-bridge

Open-source desktop ecosystem that runs local llama.cpp models and exposes OpenAI, Anthropic, Gemini, and OpenRouter-compatible APIs. No terminal — a single app for Windows, macOS, and Linux.

Connect Codex, Claude Code, Gemini CLI, and OpenRouter clients to your local GGUF models via a custom base URL.

## Features
- Browse and install models from Hugging Face Hub or custom URLs
- Local model library with download progress
- Serve models via llama.cpp server (one subprocess per model)
- OpenAI-compatible: `/v1/chat/completions`, `/v1/completions`, `/v1/models`
- Anthropic-compatible: `/v1/messages`
- Gemini-compatible: `/v1beta/models/{model}:generateContent`
- Desktop app (Electron) — no terminal required
- Cross-platform: Windows (.exe), macOS (.app/.dmg), Linux (.AppImage/.deb)

## Connect your CLI tools

Point your tools at `http://localhost:8000`:

| Tool | Env Var / Config |
|------|------------------|
| Codex | `CODEX_API_BASE=http://localhost:8000/v1` |
| Claude Code | `ANTHROPIC_BASE_URL=http://localhost:8000` |
| Gemini CLI | Endpoint: `http://localhost:8000/v1beta` |
| OpenRouter clients | OpenAI-compatible base URL: `http://localhost:8000/v1` |

## Project Structure
```
local-bridge/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI gateway + all protocol adapters
│   │   ├── database.py      # SQLite catalog
│   │   ├── hf_client.py     # Hugging Face Hub client
│   │   ├── downloader.py    # Async download manager
│   │   ├── server_manager.py# llama.cpp subprocess control
│   │   ├── schemas.py       # Pydantic models
│   │   ├── openai_adapter.py
│   │   ├── anthropic_adapter.py
│   │   ├── gemini_adapter.py
│   │   └── models/          # downloaded GGUF files
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── electron/
│   ├── index.html           # React UI (bundled by Vite)
│   ├── package.json
│   └── electron-builder.json
├── LICENSE (MIT)
└── README.md
```

## Quick Start (No Terminal Required)

### Windows
1. Download the zip and extract it.
2. Double-click `run-windows.bat`
3. Open `http://localhost:8000` in your browser
4. Install llama.cpp server (see below) then serve models from the UI

### macOS
1. Download the zip and extract it.
2. Open Terminal, drag `run-mac.sh` into the Terminal window, press Enter
   (or run: `chmod +x run-mac.sh && ./run-mac.sh`)
3. Open `http://localhost:8000` in your browser

### Linux
1. Download the zip and extract it.
2. Run: `chmod +x run-linux.sh && ./run-linux.sh`
3. Open `http://localhost:8000` in your browser

## Install llama.cpp server (Required for serving models)

local-bridge needs the llama.cpp `llama-server` binary to run local models.

### Download prebuilt
Get the latest release from: https://github.com/ggerganov/llama.cpp/releases

Look for `llama-server` (or `llama-server.exe` on Windows).

### Place it
Put the binary anywhere and set the `LLAMA_SERVER_BIN` environment variable:

- Windows: `set LLAMA_SERVER_BIN=C:\path\to\llama-server.exe`
- macOS/Linux: `export LLAMA_SERVER_BIN=/path/to/llama-server`

Or edit `run-windows.bat` / `run-mac.sh` / `run-linux.sh` and update the path.

### Build from source
```bash
git clone https://github.com/ggerganov/llama.cpp.git
cd llama.cpp
make llama-server
```

## Connect your CLI tools

Point your tools at `http://localhost:8000`:

| Tool | Env Var / Config |
|------|------------------|
| Codex | `CODEX_API_BASE=http://localhost:8000/v1` |
| Claude Code | `ANTHROPIC_BASE_URL=http://localhost:8000` |
| Gemini CLI | Endpoint: `http://localhost/8000/v1beta` |
| OpenRouter clients | OpenAI-compatible base URL: `http://localhost:8000/v1` |

## GitHub Ready

This repository is structured for GitHub:
- `backend/` — Python FastAPI API
- `frontend/` — React + Electron desktop app
- `run-*.bat` / `run-*.sh` — OS-specific one-click starters
- `LICENSE` — MIT open source

## License
MIT

