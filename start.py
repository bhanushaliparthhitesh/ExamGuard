"""ExamGuard desktop launcher. Installs dependencies only on first use."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import urllib.request
import venv
import webbrowser

ROOT = Path(__file__).resolve().parent
ENV = ROOT / ".venv"
PYTHON = ENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
URL = "http://127.0.0.1:8765"


def ready(url):
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(url, timeout=2) as r:
            return r.status == 200
    except OSError:
        return False


def main():
    os.chdir(ROOT)
    if sys.version_info < (3, 10):
        sys.exit("Please install Python 3.11 or 3.12.")
    if ready(URL + "/state"):
        webbrowser.open(URL)
        return
    if not PYTHON.exists():
        print("Creating local Python environment...", flush=True)
        venv.create(ENV, with_pip=True)
    if not (ENV / "ready").exists():
        subprocess.run([PYTHON, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        (ENV / "ready").touch()
    if not (ROOT / "data/mumbai.pdf").exists():
        if subprocess.call([PYTHON, "setup_demo.py"]):
            print("Sample unavailable. Use Open PDF to choose a local document.")
    tool = shutil.which("ollama")
    server = None
    app = None
    try:
        if tool:
            api = "http://127.0.0.1:11434/api/tags"
            localenv = dict(os.environ, OLLAMA_HOST="127.0.0.1:11434", OLLAMA_NO_CLOUD="1")
            if not ready(api):
                server = subprocess.Popen([tool, "serve"], env=localenv)
                for _ in range(30):
                    if ready(api):
                        break
                    time.sleep(0.5)
            if ready(api):
                for model in ["qwen2.5:1.5b", "all-minilm"]:
                    if subprocess.call(
                        [tool, "show", model],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        env=localenv,
                    ):
                        print("Downloading missing local model", model, flush=True)
                        if subprocess.call([tool, "pull", model], env=localenv):
                            print("Model setup incomplete. See README.")
        else:
            print("Install Ollama for AI answers. Launching keyword search only.")
        app = subprocess.Popen([PYTHON, "app.py"])
        for _ in range(45):
            if app.poll() is not None:
                sys.exit("App could not start. Check for another program on port 8765.")
            if ready(URL + "/state"):
                print("Open " + URL + "  |  Stop with Ctrl+C.", flush=True)
                if not os.environ.get("EXAMGUARD_NO_BROWSER"):
                    webbrowser.open(URL)
                break
            time.sleep(0.4)
        app.wait()
    except KeyboardInterrupt:
        pass
    finally:
        for p in (app, server):
            if p and p.poll() is None:
                p.terminate()


if __name__ == "__main__":
    main()
