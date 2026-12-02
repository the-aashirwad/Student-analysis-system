"""
Launcher script for the Student Performance Analysis System Web UI.
Starts the built-in Python HTTP server and automatically opens Google Chrome.
"""

from pathlib import Path
import subprocess
import sys
import threading
import webbrowser

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app import create_server

CHROME_LOCATIONS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]


def launch_chrome(url: str = "http://127.0.0.1:5000") -> None:
    """Launch Google Chrome to the specified URL or fallback to default browser."""
    for loc in CHROME_LOCATIONS:
        if Path(loc).exists():
            try:
                subprocess.Popen([loc, url])
                print(f"\n[✓] Successfully launched Google Chrome at: {url}\n")
                return
            except Exception as exc:
                print(f"[!] Failed to launch Chrome binary directly ({exc}). Falling back...")

    try:
        webbrowser.open_new(url)
        print(f"\n[✓] Opened web browser at: {url}\n")
    except Exception as exc:
        print(f"[!] Could not open browser automatically: {exc}")
        print(f"    Please open Google Chrome and navigate to {url}")


if __name__ == "__main__":
    host = "127.0.0.1"
    port = 5000
    url = f"http://{host}:{port}"

    print("\n" + "=" * 60)
    print("  Student Performance Analysis System — Web Front End")
    print(f"  Starting server at {url} ...")
    print("=" * 60 + "\n")

    server = create_server(host=host, port=port)
    threading.Timer(1.2, launch_chrome, args=(url,)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[!] Shutting down server gracefully. Goodbye!")
        server.shutdown()
