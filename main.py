from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os
from datetime import timedelta, datetime
import time
from contextlib import asynccontextmanager

from database import init_db
from security import security_manager
from routes import router

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for the FastAPI application.
    
    Handles startup (DB initialization, Security setup) and shutdown events.
    """
    # Startup
    init_db()
    
    # Initialize SecurityManager with a master password
    # In production, this should come from a secure environment variable
    master_password = os.environ.get("MASTER_PASSWORD", "local_gateway_default_secret")
    security_manager.initialize(master_password)
    
    yield
    # Shutdown (if needed)

app = FastAPI(title="Local AI Gateway", lifespan=lifespan)

# CORS Middleware
# Configured to allow all origins for local development convenience.
# In production, restrict this to specific domains.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Include API Routes
app.include_router(router)

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Serves the main dashboard HTML."""
    with open("templates/index.html", "r") as f:
        return f.read()

@app.get("/login.html", response_class=HTMLResponse)
async def read_login():
    """Serves the login page HTML."""
    with open("templates/login.html", "r") as f:
        return f.read()

@app.get("/playground", response_class=HTMLResponse)
async def read_playground():
    """Serves the advanced Playground Pro interface (Code Editor)."""
    with open("templates/playground_app.html", "r") as f:
        return f.read()

@app.get("/playground/chat", response_class=HTMLResponse)
async def read_playground_chat():
    """Serves the simple Chat Playground interface."""
    with open("templates/playground_simple.html", "r") as f:
        return f.read()

@app.get("/health")
async def health_check():
    """Simple heartbeat endpoint."""
    return {"status": "ok", "timestamp": time.time()}

if __name__ == "__main__":
    import uvicorn
    # Start the server with hot reload enabled for development
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
