"""
AgriShield AI - Main Application Launcher
Runs the FastAPI server with Uvicorn and opens the browser.
"""

import os
import sys
import webbrowser

# Add project root to Python path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
sys.path.insert(0, os.path.join(BASE_DIR, "backend"))

import uvicorn

if __name__ == "__main__":
    host = "127.0.0.1"
    port = 8000
    app_url = f"http://{host}:{port}/"

    print("\n" + "=" * 65)
    print(" 🌿 AgriShield AI: Plant Disease Identification & Treatment Advisor")
    print(f" Web Application starting at: {app_url}")
    print("=" * 65 + "\n")

    # Attempt to open browser automatically
    try:
        webbrowser.open(app_url)
    except Exception:
        pass

    uvicorn.run("backend.app:app", host=host, port=port, reload=False, log_level="info")
