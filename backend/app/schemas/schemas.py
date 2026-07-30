from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# ─── Auth Schemas ─────────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    username: str
    role: str

class UserOut(BaseModel):
    id: int
    username: str
    email: str
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Threat Schemas ────────────────────────────────────────────────────────────

class ThreatOut(BaseModel):
    id: int
    timestamp: datetime
    source_ip: str
    destination_ip: str
    source_port: Optional[int]
    destination_port: Optional[int]
    protocol: Optional[str]
    attack_type: str
    severity: str
    confidence_score: float
    ml_model: Optional[str]
    packet_size: Optional[int]
    byte_rate: Optional[float]
    packet_rate: Optional[float]
    is_resolved: bool

    class Config:
        from_attributes = True

class ThreatListResponse(BaseModel):
    items: List[ThreatOut]
    total: int
    page: int
    page_size: int
    total_pages: int


# ─── Dashboard Schemas ─────────────────────────────────────────────────────────

class DashboardStats(BaseModel):
    total_packets: int
    safe_traffic: int
    threats_detected: int
    high_risk_attacks: int
    critical_attacks: int
    threat_rate: float
    packets_per_minute: float

class AttackDistribution(BaseModel):
    attack_type: str
    count: int
    percentage: float

class ThreatTrendPoint(BaseModel):
    date: str
    threats: int
    safe: int

class TopIP(BaseModel):
    ip: str
    count: int
    attack_types: List[str]

class TopPort(BaseModel):
    port: int
    count: int
    protocol: str


# ─── Alert Schemas ─────────────────────────────────────────────────────────────

class AlertOut(BaseModel):
    id: int
    threat_id: Optional[int]
    timestamp: datetime
    alert_type: str
    message: str
    severity: str
    is_read: bool

    class Config:
        from_attributes = True


# ─── Packet / Prediction Schemas ──────────────────────────────────────────────

class PacketInput(BaseModel):
    source_ip: str = "192.168.1.1"
    destination_ip: str = "10.0.0.1"
    source_port: int = 54321
    destination_port: int = 80
    protocol: str = "TCP"
    packet_size: float = 512.0
    duration: float = 0.5
    byte_rate: float = 5000.0
    packet_rate: float = 20.0
    connections_per_sec: float = 5.0
    flags: str = "ACK"

class PredictionResult(BaseModel):
    attack_type: str
    severity: str
    confidence_score: float
    ml_model: str
    is_anomaly: bool
