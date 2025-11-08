// frontend/main.js

const {
  app,
  BrowserWindow,
  globalShortcut,
  ipcMain,
  Tray,
  Menu,
  screen,
  nativeImage,
} = require("electron");
const path = require("path");
const fs = require("fs");
const { spawn } = require("child_process");
const { ensurePython, installDeps } = require("./utils/setupBackend");

let win;
let tray = null;
let isBubbleMode = true;
let backendProcess = null;

// ----------------------
// 🚀 Auto-start Backend (with Python check & setup)
// ----------------------
function startBackend() {
  const backendPath = path.join(__dirname, "../backend");

  try {
    console.log("🧠 Checking Python environment...");
    const pythonCmd = ensurePython(); // Auto-installs if missing
    installDeps(pythonCmd); // Installs requirements.txt if needed

    console.log(`🚀 Starting backend server using ${pythonCmd}...`);
    backendProcess = spawn(
      pythonCmd,
      ["-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000"],
      { cwd: backendPath, shell: true }
    );

    backendProcess.stdout.on("data", (data) => console.log(`[Backend]: ${data}`));
    backendProcess.stderr.on("data", (data) => console.error(`[Backend ERROR]: ${data}`));
    backendProcess.on("close", (code) => console.log(`⚙️ Backend exited with code ${code}`));
  } catch (error) {
    console.error("❌ Failed to start backend:", error);
  }
}

// ----------------------
// ✅ Create Main Window
// ----------------------
function createWindow() {
  win = new BrowserWindow({
    width: 420,
    height: 640,
    frame: false,
    transparent: true,
    alwaysOnTop: true,
    resizable: false,
    roundedCorners: true,
    vibrancy: "under-window",
    backgroundColor: "#00000000",
    hasShadow: true,
    show: false, // start hidden
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      nodeIntegration: false,
      contextIsolation: true,
    },
  });

  win.loadFile(path.join(__dirname, "renderer/index.html"));

  win.once("ready-to-show", () => {
    setTimeout(() => enterBubbleMode(), 250);
    createTray();
    fadeInWindow();
  });

  win.on("close", (e) => {
    if (!app.isQuiting) {
      e.preventDefault();
      win.hide();
    }
  });
}

// ----------------------
// 🎨 Smooth Fade-In Animation
// ----------------------
function fadeInWindow() {
  let opacity = 0;
  win.setOpacity(opacity);
  win.show();
  const fade = setInterval(() => {
    opacity += 0.1;
    win.setOpacity(opacity);
    if (opacity >= 1) clearInterval(fade);
  }, 25);
}

// ----------------------
// 🧊 Tray (menu bar icon)
// ----------------------
function createTray() {
  const iconPath = path.join(__dirname, "renderer", "assets", "iconTemplate.png");

  if (!fs.existsSync(iconPath)) {
    console.warn("⚠️ Tray icon not found. Skipping tray creation.");
    return;
  }

  try {
    const trayImage = nativeImage.createFromPath(iconPath).resize({ width: 22, height: 22 });
    if (trayImage.isEmpty()) throw new Error("Invalid icon format");

    tray = new Tray(trayImage);
    tray.setToolTip("Local AI Assistant");

    const contextMenu = Menu.buildFromTemplate([
      { label: "Show Assistant", click: showWindow },
      { label: "Voice Command", click: triggerVoiceMode },
      { type: "separator" },
      {
        label: "Quit Local AI",
        click: () => {
          app.isQuiting = true;
          if (backendProcess) backendProcess.kill("SIGINT");
          app.quit();
        },
      },
    ]);

    tray.setContextMenu(contextMenu);
    tray.on("click", () => (win.isVisible() ? win.hide() : showWindow()));
    console.log("✅ Tray created successfully.");
  } catch (err) {
    console.error("❌ Tray creation failed:", err);
  }
}

// ----------------------
// 🪟 Window Controls
// ----------------------
function showWindow() {
  if (!win) return;
  if (isBubbleMode) exitBubbleMode();
  win.show();
  win.focus();
  win.setAlwaysOnTop(true, "floating");
}

function hideWindow() {
  if (!win) return;
  win.hide();
}

function triggerVoiceMode() {
  if (!win) return;
  try {
    win.webContents.send("trigger-voice-mode");
    console.log("🎙️ Voice mode triggered.");
  } catch (err) {
    console.error("Voice mode trigger failed:", err);
  }
}

// ----------------------
// 💬 Bubble Mode Logic
// ----------------------
function enterBubbleMode() {
  if (!win) return;
  isBubbleMode = true;
  win.setSize(92, 92, true);
  const { width, height } = screen.getPrimaryDisplay().workAreaSize;
  win.setPosition(width - 120, height - 120);
  win.webContents.send("enter-bubble-mode");
  win.setAlwaysOnTop(true, "floating");
  win.showInactive();
}

function exitBubbleMode() {
  if (!win) return;
  isBubbleMode = false;
  win.setSize(420, 640, true);
  win.center();
  win.webContents.send("exit-bubble-mode");
  win.setAlwaysOnTop(true, "floating");
  win.show();
}

function toggleBubbleMode() {
  if (!win) return;
  if (isBubbleMode) exitBubbleMode();
  else enterBubbleMode();
}

// ----------------------
// 📡 IPC Communication
// ----------------------
ipcMain.on("toggle-hide", () => (win.isVisible() ? hideWindow() : showWindow()));
ipcMain.on("bubble-drag-start", (event) => (event.returnValue = true));
ipcMain.on("bubble-drag-move", (event, pos) => {
  if (isBubbleMode && win) win.setPosition(Math.round(pos.x - 46), Math.round(pos.y - 46));
});
ipcMain.on("bubble-drag-end", () => {});

// ----------------------
// 🧠 App Lifecycle + Shortcuts
// ----------------------
app.whenReady().then(() => {
  startBackend();
  createWindow();

  const toggleShortcut = process.platform === "darwin" ? "CommandOrControl+Shift+A" : "Control+Shift+A";
  const voiceShortcut = process.platform === "darwin" ? "CommandOrControl+Shift+M" : "Control+Shift+M";

  const toggleSuccess = globalShortcut.register(toggleShortcut, toggleBubbleMode);
  const voiceSuccess = globalShortcut.register(voiceShortcut, triggerVoiceMode);

  if (toggleSuccess) console.log(`✅ Shortcut registered: ${toggleShortcut}`);
  else console.warn(`⚠️ Failed to register: ${toggleShortcut}`);

  if (voiceSuccess) console.log(`🎙️ Voice shortcut registered: ${voiceShortcut}`);
  else console.warn(`⚠️ Failed to register: ${voiceShortcut}`);

  app.on("will-quit", () => {
    globalShortcut.unregisterAll();
    if (backendProcess) backendProcess.kill("SIGINT");
  });
});

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") {
    // Keep running in tray mode
  }
});

app.on("activate", () => {
  if (BrowserWindow.getAllWindows().length === 0) createWindow();
});
