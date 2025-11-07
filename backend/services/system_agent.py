import os
import platform
import subprocess

def open_app(app_name: str) -> str:
    """
    Opens an application by name (Mac or Windows).
    """
    system = platform.system()
    try:
        if system == "Darwin":  # macOS
            subprocess.run(["open", "-a", app_name])
        elif system == "Windows":
            os.startfile(app_name)
        else:
            subprocess.run([app_name])
        return f"✅ Opened {app_name}"
    except Exception as e:
        return f"⚠️ Failed to open {app_name}: {e}"

def control_volume(level: int) -> str:
    """
    Sets system volume (Mac only).
    """
    system = platform.system()
    try:
        if system == "Darwin":  # macOS
            os.system(f"osascript -e 'set volume output volume {level}'")
            return f"🔊 Volume set to {level}%"
        elif system == "Windows":
            return "⚙️ Volume control not yet implemented for Windows"
        else:
            return "⚙️ Volume control not supported on this OS"
    except Exception as e:
        return f"⚠️ Failed to control volume: {e}"

def get_active_window() -> str:
    """
    Returns the title of the active window (Mac only).
    """
    system = platform.system()
    try:
        if system == "Darwin":
            result = subprocess.run(
                ["osascript", "-e", 'tell application "System Events" to get name of first application process whose frontmost is true'],
                capture_output=True, text=True
            )
            return f"🪟 Active window: {result.stdout.strip()}"
        elif system == "Windows":
            return "🪟 Active window detection not yet implemented for Windows"
        else:
            return "🪟 Not supported on this OS"
    except Exception as e:
        return f"⚠️ Failed to get active window: {e}"
