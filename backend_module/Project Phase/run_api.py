"""
Run API server with correct path configuration
"""
import os
import sys

# Add the Project Phase directory to path
project_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_dir)

# Change to Project Phase directory
os.chdir(project_dir)

# Now run uvicorn
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "api.api_main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )

