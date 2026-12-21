"""Start the web UI on http://localhost:8501."""

import subprocess
import sys

if __name__ == "__main__":
    subprocess.run([sys.executable, "-m", "streamlit", "run", "frontend/app.py"])
