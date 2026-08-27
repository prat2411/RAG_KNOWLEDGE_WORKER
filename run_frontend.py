#!/usr/bin/env python
"""Quick script to run the Streamlit frontend."""

import subprocess
import sys
import os

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    print("🚀 Starting Streamlit Frontend...")
    print("📍 Frontend will run on http://localhost:8501")
    print("Press Ctrl+C to stop\n")
    
    try:
        subprocess.run(
            [sys.executable, "-m", "streamlit", "run", "frontend/app.py", "--server.port=8501"],
            check=False
        )
    except KeyboardInterrupt:
        print("\n\n✓ Frontend stopped cleanly")
        sys.exit(0)
