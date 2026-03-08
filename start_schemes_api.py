#!/usr/bin/env python3
"""
Startup script for Government Schemes API
Runs FastAPI service on port 8000
"""

import subprocess
import sys
import os

def main():
    # Set environment variables
    os.environ.setdefault("PORT", "8000")
    
    # Start the FastAPI service
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "government_schemes_api:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload"
        ], check=True)
    except KeyboardInterrupt:
        print("\nShutting down Government Schemes API...")
    except Exception as e:
        print(f"Error starting API: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()