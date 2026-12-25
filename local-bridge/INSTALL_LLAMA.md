# Install llama.cpp server (Required for serving models)

local-bridge needs the llama.cpp `llama-server` binary to run local models.

## Download prebuilt
Get the latest release from: https://github.com/ggerganov/llama.cpp/releases

Look for `llama-server` (or `llama-server.exe` on Windows).

## Place it
Put the binary anywhere and set the `LLAMA_SERVER_BIN` environment variable:

- Windows: `set LLAMA_SERVER_BIN=C:\path\to\llama-server.exe`
- macOS/Linux: `export LLAMA_SERVER_BIN=/path/to/llama-server`

Or edit `run-windows.bat` / `run-mac.sh` / `run-linux.sh` and update the path.

## Build from source
```bash
git clone https://github.com/ggerganov/llama.cpp.git
cd llama.cpp
make llama-server
```

## Verify
The backend root endpoint `/` reports `llama_server_available: true` when found.

