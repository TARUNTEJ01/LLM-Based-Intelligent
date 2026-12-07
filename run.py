import os
import sys
import time
import socket
import webbrowser
import threading

# Reconfigure stdout and stderr for UTF-8 on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

import uvicorn


def find_free_port(start_port=8000, max_tries=50):
    """Finds an available port starting from start_port."""
    for port in range(start_port, start_port + max_tries):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    return start_port


def open_browser(port: int):
    time.sleep(1.5)
    url = f"http://127.0.0.1:{port}"
    print("\n" + "=" * 60)
    print(f"[*] Application successfully running at: {url}")
    print("[*] Opening browser automatically...")
    print("=" * 60 + "\n")
    try:
        webbrowser.open(url)
    except Exception as e:
        print(f"[*] Note: Could not open browser automatically: {e}")
        print(f"[*] Please open {url} manually in your browser.")


if __name__ == "__main__":
    # Ensure project root is in sys.path
    project_dir = os.path.dirname(os.path.abspath(__file__))
    if project_dir not in sys.path:
        sys.path.insert(0, project_dir)

    # Find an open port
    port = find_free_port(8000)

    print("=" * 60)
    print("  LLM Based Intelligent Tutoring System")
    print(f"  Starting server on http://127.0.0.1:{port}")
    print("=" * 60)

    # Start browser opener in background thread
    threading.Thread(target=open_browser, args=(port,), daemon=True).start()

    # Start Uvicorn server
    try:
        uvicorn.run("backend.main:app", host="127.0.0.1", port=port, reload=False)
    except KeyboardInterrupt:
        print("\n[*] Server stopped.")
