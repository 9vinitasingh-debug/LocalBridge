# LocalBridge

Run local LLMs with `llama.cpp` and connect **Claude Code**, **Codex**, **Gemini CLI**, or any OpenAI/Anthropic/Gemini-compatible tool through a single local endpoint (`http://localhost:8000`).

## Features
- **Local `llama.cpp` Server Management** powered by a Python FastAPI backend and SQLite model catalog
- **Multi-Protocol Adapters** supporting OpenAI, Anthropic, Gemini, and OpenRouter formats
- **One-Command Startup** scripts for Windows, macOS, and Linux

## Quick Start

1. **Download or clone this repository**, then open the `local-bridge` folder.
2. **Start the server** for your operating system:
   - **Windows:** Double-click `run-windows.bat` (no terminal setup needed).
   - **macOS / Linux:** Open a terminal inside `local-bridge` and run:
     ```bash
     chmod +x run-mac.sh run-linux.sh
     ./run-mac.sh   # or ./run-linux.sh
     ```
3. **Connect your AI coding CLI** to the local bridge at:
   ```text
   http://localhost:8000
   ```

## License
MIT License — free for personal and commercial use.
