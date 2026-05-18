#!/usr/bin/env python
"""
Run the Deepfake Detection Backend Server
"""
import os
import sys
import threading
import webbrowser

# Change to backend directory (use repo-relative path so it works on any machine)
from pathlib import Path

repo_root = Path(__file__).resolve().parent
backend_dir = repo_root / "backend"
os.chdir(str(backend_dir))
sys.path.insert(0, str(backend_dir))

# Now run the main app
if __name__ == "__main__":
    from main import app
    import uvicorn
    
    url = "http://localhost:8000"
    print("=" * 60)
    print("🚀 Starting Deepfake Detection API Server")
    print("=" * 60)
    print(f"URL: {url}")
    print("API Docs: http://localhost:8000/docs")
    print("=" * 60)

    # Open the browser shortly after startup begins.
    timer = threading.Timer(1.0, webbrowser.open, args=(url,))
    timer.daemon = True
    timer.start()
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
