# Truly AI - Local AI Assistant

A desktop AI assistant application built with Electron (frontend) and FastAPI (Python backend).

## Features

- 🎙️ Voice input/output capabilities
- 💬 Text-based AI chat interface
- 🖥️ Fullscreen mode support
- 🫧 Bubble mode for floating window
- 🔐 Local processing (no cloud dependencies)

## Prerequisites

- **Node.js** (v16 or higher)
- **Python** (v3.8 or higher)
- **npm** (comes with Node.js)

## Installation & Setup

### 1. Install Frontend Dependencies
```bash
cd frontend
npm install
```

### 2. Install Backend Dependencies
```bash
cd backend
pip install -r requirements.txt
```

## Running the App

### Method 1: Automatic Launch (Recommended)
The Electron app automatically starts the backend server when launched:

```bash
cd frontend
npm start
```

This will:
- Automatically check and install Python dependencies
- Start the FastAPI backend on port 8000
- Launch the Electron frontend
- Register global shortcuts

### Method 2: Manual Launch (Development)
Start backend and frontend separately:

#### Terminal 1 - Start Backend:
```bash
cd backend
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

#### Terminal 2 - Start Frontend:
```bash
cd frontend
npm start
```

## Global Shortcuts

Once the app is running, you can use these global shortcuts:

- **`Ctrl+Shift+A`** (Windows/Linux) or **`Cmd+Shift+A`** (Mac) - Toggle app visibility (show/hide)
- **`Ctrl+Shift+M`** (Windows/Linux) or **`Cmd+Shift+M`** (Mac) - Trigger voice mode
- **`Ctrl+Shift+F`** (Windows/Linux) or **`Cmd+Shift+F`** (Mac) - Toggle fullscreen mode

## App Modes

### Bubble Mode
- Floating circular window that stays on top
- Can be dragged around the screen
- Minimal interface for quick interactions

### Fullscreen Mode
- Full desktop experience
- Complete AI assistant interface
- All features and settings accessible

## Troubleshooting

### Port 8000 Already in Use
If you get a port conflict error:
```bash
# Find and kill processes using port 8000
netstat -ano | findstr :8000
taskkill /F /PID <PID>
```

### Backend Not Responding
1. Check if Python process is running: `tasklist | findstr python`
2. Verify backend is accessible: `curl http://127.0.0.1:8000/ping`
3. Restart backend manually if needed

### Frontend Issues
1. Reinstall dependencies: `npm install`
2. Clear npm cache: `npm cache clean --force`
3. Restart the app

## Development

### Building the App
```bash
cd frontend
npm run build
```

This creates a distributable package in the `dist` folder.

### Project Structure
```
Local_AI/
├── frontend/          # Electron app
│   ├── main.js        # Main Electron process
│   ├── preload.js     # Preload script
│   ├── renderer/      # UI files
│   └── package.json
├── backend/           # FastAPI server
│   ├── main.py        # Main API server
│   ├── services/      # AI services
│   └── requirements.txt
└── README.md
```

## API Endpoints

- `GET /ping` - Health check
- `POST /execute` - Execute AI commands
- `GET /voice_mode` - Trigger voice input mode

## License

MIT
