"""Start the API and the web UI together. Press Ctrl+C to stop both."""

import subprocess
import sys

if __name__ == "__main__":
    backend = subprocess.Popen([sys.executable, "run_backend.py"])
    try:
        subprocess.run([sys.executable, "run_frontend.py"])
    except KeyboardInterrupt:
        pass
    finally:
        backend.terminate()
