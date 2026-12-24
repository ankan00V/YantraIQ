# Copyright (c) 2026 Ankan Ghosh
# All rights reserved.

"""
WebSocket manager for real-time updates
"""
from typing import List, Dict
from fastapi import WebSocket
import json
import asyncio
from datetime import datetime


class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.user_connections: Dict[int, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: int = None):
        await websocket.accept()
        self.active_connections.append(websocket)
        
        if user_id:
            if user_id not in self.user_connections:
                self.user_connections[user_id] = []
            self.user_connections[user_id].append(websocket)

    def disconnect(self, websocket: WebSocket, user_id: int = None):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        
        if user_id and user_id in self.user_connections:
            if websocket in self.user_connections[user_id]:
                self.user_connections[user_id].remove(websocket)
            if not self.user_connections[user_id]:
                del self.user_connections[user_id]

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        await websocket.send_json(message)

    async def broadcast(self, message: dict):
        """Broadcast to all connected clients"""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)
        
        # Clean up disconnected clients
        for conn in disconnected:
            self.disconnect(conn)

    async def broadcast_to_user(self, message: dict, user_id: int):
        """Broadcast to specific user's connections"""
        if user_id in self.user_connections:
            disconnected = []
            for connection in self.user_connections[user_id]:
                try:
                    await connection.send_json(message)
                except Exception:
                    disconnected.append(connection)
            
            # Clean up disconnected clients
            for conn in disconnected:
                self.disconnect(conn, user_id)

    async def broadcast_dashboard_update(self, data: dict):
        """Broadcast dashboard statistics update"""
        message = {
            "type": "dashboard_update",
            "timestamp": datetime.utcnow().isoformat(),
            "data": data
        }
        await self.broadcast(message)

    async def broadcast_asset_update(self, asset_id: int, data: dict):
        """Broadcast asset-specific update"""
        message = {
            "type": "asset_update",
            "asset_id": asset_id,
            "timestamp": datetime.utcnow().isoformat(),
            "data": data
        }
        await self.broadcast(message)

    async def broadcast_risk_alert(self, asset_id: int, risk_level: str, details: dict):
        """Broadcast high-risk alert"""
        message = {
            "type": "risk_alert",
            "asset_id": asset_id,
            "risk_level": risk_level,
            "timestamp": datetime.utcnow().isoformat(),
            "details": details
        }
        await self.broadcast(message)

    async def broadcast_maintenance_alert(self, maintenance_id: int, asset_id: int, details: dict):
        """Broadcast maintenance alert"""
        message = {
            "type": "maintenance_alert",
            "maintenance_id": maintenance_id,
            "asset_id": asset_id,
            "timestamp": datetime.utcnow().isoformat(),
            "details": details
        }
        await self.broadcast(message)


# Global connection manager instance
manager = ConnectionManager()


async def simulate_telemetry_updates():
    """
    Background task to simulate real-time telemetry updates
    In production, this would be triggered by actual sensor data
    """
    import random
    from app.database import SessionLocal
    from app.models import Asset, UsageLog
    from datetime import datetime, timedelta
    
    while True:
        try:
            await asyncio.sleep(5)  # Update every 5 seconds
            
            db = SessionLocal()
            try:
                # Get a random active asset
                assets = db.query(Asset).filter(Asset.status == 'active').limit(10).all()
                if not assets:
                    continue
                
                asset = random.choice(assets)
                
                # Simulate new telemetry reading
                new_reading = {
                    "asset_id": asset.id,
                    "asset_name": asset.name,
                    "temperature": round(random.uniform(60, 95), 1),
                    "vibration": round(random.uniform(0.5, 3.5), 2),
                    "runtime_hours": asset.condition_score / 10,
                    "condition_score": asset.condition_score,
                    "risk_level": asset.risk_level
                }
                
                # Broadcast telemetry update
                await manager.broadcast_asset_update(asset.id, new_reading)
                
                # If high risk, send alert
                if asset.risk_level == 'high' and random.random() < 0.3:
                    await manager.broadcast_risk_alert(
                        asset.id,
                        'high',
                        {
                            "asset_name": asset.name,
                            "message": f"Asset {asset.name} requires immediate attention",
                            "predicted_failure": asset.predicted_failure_date.isoformat() if asset.predicted_failure_date else None
                        }
                    )
                
            finally:
                db.close()
                
        except Exception as e:
            print(f"Error in telemetry simulation: {e}")
            await asyncio.sleep(5)

