"""Single-command launcher for DiagnoGen (FastAPI backend + Streamlit frontend)."""
from __future__ import annotations
import os
import signal
import subprocess
import sys
import time
import urllib.request


def wait_for_backend(url: str, timeout_s: float = 30.0) -> bool:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1.5) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.4)
    return False


def main():
    env = os.environ.copy()
    env.setdefault("DIAGNOGEN_API", "http://127.0.0.1:8000/api/v1")

    api_cmd = [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
    ui_cmd = [
        sys.executable, "-m", "streamlit", "run", "frontend/streamlit_app.py",
        "--server.port", "8501", "--server.headless", "true",
    ]

    print("[DiagnoGen] Starting FastAPI backend on http://127.0.0.1:8000 ...")
    api_proc = subprocess.Popen(api_cmd, env=env)

    if not wait_for_backend("http://127.0.0.1:8000/api/v1/health"):
        print("[DiagnoGen] ERROR: Backend failed to become healthy within 30s.")
        api_proc.terminate()
        sys.exit(1)

    print("[DiagnoGen] Backend is healthy. Starting Streamlit UI on http://localhost:8501 ...")
    ui_proc = subprocess.Popen(ui_cmd, env=env)

    def shutdown(*_):
        for p in (ui_proc, api_proc):
            if p.poll() is None:
                p.terminate()
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    try:
        while api_proc.poll() is None and ui_proc.poll() is None:
            time.sleep(1.0)
    finally:
        shutdown()


if __name__ == "__main__":
    main()
