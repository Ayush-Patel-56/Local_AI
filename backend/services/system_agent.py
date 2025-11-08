import os
import platform
import subprocess
import time

def open_app(app_name: str) -> str:
    """
    Opens or focuses an application by name (macOS or Windows).
    - Checks if app exists
    - Checks if it's already running
    - Opens if not, then verifies launch success
    """
    system = platform.system()

    try:
        if system == "Darwin":  # macOS
            app_path = f"/Applications/{app_name}.app"

            # 1️⃣ Check if app exists
            if not os.path.exists(app_path):
                return f"⚠️ App '{app_name}' not found in /Applications."

            # 2️⃣ Check if app is already running
            check = subprocess.run(["pgrep", "-x", app_name],
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if check.returncode == 0:
                # App is already running → bring it forward
                subprocess.run([
                    "osascript", "-e",
                    f'tell application "{app_name}" to activate'
                ])
                return f"✅ {app_name} is already running, bringing it to front."

            # 3️⃣ Launch app
            subprocess.run(["open", "-a", app_name])

            # 4️⃣ Verify launch success (wait and check again)
            for _ in range(10):  # wait up to ~5 seconds
                time.sleep(0.5)
                verify = subprocess.run(["pgrep", "-x", app_name],
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                if verify.returncode == 0:
                    subprocess.run([
                        "osascript", "-e",
                        f'tell application "{app_name}" to activate'
                    ])
                    return f"🚀 Successfully opened {app_name}."
            return f"⚠️ Tried to open {app_name}, but couldn’t verify that it started."

        elif system == "Windows":
            try:
                os.startfile(app_name)
                # Optional: verification via tasklist can be added later
                return f"🚀 Attempted to open {app_name} (Windows)."
            except Exception:
                return f"⚠️ Could not open '{app_name}' on Windows. Try using full path."

        else:
            # Linux / Other
            subprocess.run([app_name])
            return f"🚀 Attempted to open {app_name} (Linux)."

    except Exception as e:
        return f"⚠️ Failed to open {app_name}: {e}"


def control_volume(level: int) -> str:
    """
    Sets system volume (0–100) for macOS.
    """
    system = platform.system()
    level = max(0, min(100, level))  # clamp 0–100

    try:
        if system == "Darwin":  # macOS
            os.system(f"osascript -e 'set volume output volume {level}'")
            return f"🔊 Volume set to {level}%"
        elif system == "Windows":
            return "⚙️ Volume control for Windows not implemented yet."
        else:
            return "⚙️ Volume control not supported on this OS."
    except Exception as e:
        return f"⚠️ Failed to control volume: {e}"


def get_active_window() -> str:
    """
    Returns the currently active (frontmost) app name on macOS.
    """
    system = platform.system()

    try:
        if system == "Darwin":
            result = subprocess.run(
                [
                    "osascript",
                    "-e",
                    'tell application "System Events" to get name of first process whose frontmost is true',
                ],
                capture_output=True,
                text=True,
            )
            app_name = result.stdout.strip()
            if app_name:
                return f"🪟 Active window: {app_name}"
            else:
                return "⚠️ Could not detect active window."

        elif system == "Windows":
            # Optional: can later use pygetwindow or win32gui
            return "🪟 Active window detection not yet implemented for Windows."

        else:
            return "🪟 Active window detection not supported on this OS."

    except Exception as e:
        return f"⚠️ Failed to get active window: {e}"
