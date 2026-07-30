"""
WebSocket endpoint for live traffic simulation
Streams real-time packet analysis results to the frontend dashboard
"""

import asyncio
import json
import random
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.services.threat_service import simulate_and_classify, _random_packet_data
from app.ml.predictor import predictor

router = APIRouter(tags=["WebSocket"])


class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def send_json(self, websocket: WebSocket, data: dict):
        await websocket.send_text(json.dumps(data))


manager = ConnectionManager()


@router.websocket("/ws/traffic")
async def traffic_websocket(websocket: WebSocket):
    await manager.connect(websocket)
    db: Session = SessionLocal()
    try:
        while True:
            # Send a simulated packet every 1.5 seconds
            pkt_data = _random_packet_data()
            result   = predictor.predict(pkt_data)

            payload = {
                "type":              "packet",
                "source_ip":         pkt_data["source_ip"],
                "destination_ip":    pkt_data["destination_ip"],
                "destination_port":  pkt_data["destination_port"],
                "protocol":          pkt_data["protocol"],
                "packet_size":       pkt_data["packet_size"],
                "byte_rate":         round(pkt_data["byte_rate"], 0),
                "packet_rate":       round(pkt_data["packet_rate"], 0),
                "attack_type":       result["attack_type"],
                "severity":          result["severity"],
                "confidence":        round(result["confidence_score"] * 100, 1),
                "is_threat":         result["attack_type"] != "Normal",
            }
            await manager.send_json(websocket, payload)
            await asyncio.sleep(1.5)

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        manager.disconnect(websocket)
    finally:
        db.close()
