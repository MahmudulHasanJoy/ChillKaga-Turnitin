"""
ChillKaga unified server — frontend + backend on ONE port (default 3000).

Usage:
    python -m uvicorn server:app --host 0.0.0.0 --port 3000

Build the web UI first:
    cd web && npm run build
"""

from pathlib import Path

from fastapi.staticfiles import StaticFiles

from api.main import app

WEB_ROOT = Path(__file__).parent / "web" / "out"

if WEB_ROOT.is_dir():
    app.mount("/", StaticFiles(directory=str(WEB_ROOT), html=True), name="frontend")
