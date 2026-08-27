"""Run both backend and frontend concurrently."""

import subprocess
import sys
import os
import time
import signal

def run_backend():
    """Start Flask backend."""
    print("🚀 Starting Flask Backend on http://localhost:5000...")
    try:
        subprocess.run(
            [sys.executable, "run_backend.py"],
            cwd=os.path.dirname(os.path.abspath(__file__))
        )
    except KeyboardInterrupt:
        pass

def run_frontend():
    """Start Streamlit frontend."""
    time.sleep(2)  # Give backend time to start
    print("🚀 Starting Streamlit Frontend on http://localhost:8501...")
    try:
        subprocess.run(
            [sys.executable, "run_frontend.py"],
            cwd=os.path.dirname(os.path.abspath(__file__))
        )
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    import threading
    
    print("\n" + "="*60)
    print("  RAG Knowledge Worker - Full Stack Startup")
    print("="*60)
    print("\n📚 Make sure you've run 'python ingest.py' first!\n")
    
    # Start services in background threads
    backend_thread = threading.Thread(target=run_backend, daemon=True)
    frontend_thread = threading.Thread(target=run_frontend, daemon=True)
    
    backend_thread.start()
    frontend_thread.start()
    
    try:
        print("\n✓ Both services starting...")
        print("  Backend:  http://localhost:5000")
        print("  Frontend: http://localhost:8501")
        print("\n  Press Ctrl+C to stop all services\n")
        
        # Keep main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n✓ Shutting down...")
        sys.exit(0)
