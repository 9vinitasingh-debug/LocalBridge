const { app, BrowserWindow, ipcMain } = require("electron");
const path = require("path");
const { spawn } = require("child_process");
const http = require("http");

let mainWindow;
let backendProcess = null;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, "preload.js"),
    },
  });

  mainWindow.loadFile(path.join(__dirname, "../dist/index.html"));
}

function startBackend() {
  const scriptPath = path.join(__dirname, "../backend/app/main.py");
  backendProcess = spawn(process.execPath, [scriptPath], {
    stdio: ["ignore", "pipe", "pipe"],
  });

  backendProcess.stdout.on("data", (data) => {
    console.log(`[backend] ${data}`);
  });

  backendProcess.stderr.on("data", (data) => {
    console.error(`[backend err] ${data}`);
  });

  backendProcess.on("close", (code) => {
    console.log(`[backend] exited with code ${code}`);
    backendProcess = null;
  });
}

function waitForBackend(url, retries = 30, delay = 500) {
  return new Promise((resolve, reject) => {
    function tryConnect(attempt) {
      const req = http.get(url, (res) => resolve(true));
      req.on("error", () => {
        if (attempt <= 0) reject(new Error("Backend not reachable"));
        else setTimeout(() => tryConnect(attempt - 1), delay);
      });
    }
    tryConnect(retries);
  });
}

app.whenReady().then(async () => {
  createWindow();
  startBackend();
  await waitForBackend("http://127.0.0.1:8000/health");

  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on("window-all-closed", () => {
  if (backendProcess) backendProcess.kill();
  if (process.platform !== "darwin") app.quit();
});

ipcMain.on("app-quit", () => {
  if (backendProcess) backendProcess.kill();
  app.quit();
});

