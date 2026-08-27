#!/usr/bin/env python
"""Quick script to run the backend Flask server."""

import subprocess
import sys
import os

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    print("🚀 Starting Flask Backend...")
    print("📍 Backend will run on http://localhost:5000")
    print("Press Ctrl+C to stop\n")
    
    try:
        subprocess.run(
            [sys.executable, "-m", "flask", "--app", "backend.app", "run", "--port", "5000"],
            check=False
        )
    except KeyboardInterrupt:
        print("\n\n✓ Backend stopped cleanly")
        sys.exit(0)
