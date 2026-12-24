# Copyright (c) 2026 Ankan Ghosh
# All rights reserved.

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .database import engine, Base
from .routers import auth, assets, bookings, maintenance, dashboard, predictive, search
from .websocket import manager, simulate_telemetry_updates
import os
import asyncio

# Create database tables
Base.metadata.create_all(bind=engine)

# Create static directory for QR codes
os.makedirs("static/qr_codes", exist_ok=True)

app = FastAPI(
    title="YantraIQ",
    description="Enterprise Asset & Resource Management System",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://frontend:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api")
app.include_router(assets.router, prefix="/api")
app.include_router(bookings.router, prefix="/api")
app.include_router(maintenance.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(predictive.router, prefix="/api")
app.include_router(search.router, prefix="/api")

# Mount static files for QR codes
app.mount("/qr_codes", StaticFiles(directory="static/qr_codes"), name="qr_codes")


@app.get("/")
def root():
    return {
        "name": "YantraIQ API",
        "version": "1.0.0",
        "status": "operational"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and receive any client messages
            data = await websocket.receive_text()
            # Echo back for testing
            await manager.send_personal_message(
                {"type": "echo", "message": data},
                websocket
            )
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@app.on_event("startup")
async def startup_event():
    """Start background tasks on application startup"""
    # Start telemetry simulation in background
    asyncio.create_task(simulate_telemetry_updates())


