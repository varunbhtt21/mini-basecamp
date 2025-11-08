"""Development server runner.

Run this file to start the development server with auto-reload.

Usage:
    python run_dev.py
"""

import os
import uvicorn

if __name__ == "__main__":
    # Set environment to development
    os.environ["APP_ENV"] = "development"

    # Run with uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
