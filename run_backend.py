"""Start the API on http://localhost:8000 (docs at /docs)."""

import uvicorn

if __name__ == "__main__":
    uvicorn.run("backend.app:app", port=8000)
