from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id             = Column(Integer, primary_key=True, index=True)
    username       = Column(String(50), unique=True, nullable=False, index=True)
    email          = Column(String(120), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role           = Column(String(20), default="admin")
    is_active      = Column(Boolean, default=True)
    created_at     = Column(DateTime(timezone=True), server_default=func.now())
    last_login     = Column(DateTime(timezone=True), nullable=True)

    audit_logs = relationship("AuditLog", back_populates="user")


class NetworkPacket(Base):
    __tablename__ = "network_packets"

    id                  = Column(Integer, primary_key=True, index=True)
    timestamp           = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    source_ip           = Column(String(45), nullable=False)
    destination_ip      = Column(String(45), nullable=False)
    source_port         = Column(Integer)
    destination_port    = Column(Integer)
    protocol            = Column(String(10))
    packet_size         = Column(Integer)
    duration            = Column(Float)
    byte_rate           = Column(Float)
    packet_rate         = Column(Float)
    connections_per_sec = Column(Float)
    flags               = Column(String(20))
    is_analyzed         = Column(Boolean, default=False)

    threat = relationship("Threat", back_populates="packet", uselist=False)


class Threat(Base):
    __tablename__ = "threats"

    id               = Column(Integer, primary_key=True, index=True)
    packet_id        = Column(Integer, ForeignKey("network_packets.id"), nullable=True)
    timestamp        = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    source_ip        = Column(String(45), nullable=False, index=True)
    destination_ip   = Column(String(45), nullable=False)
    source_port      = Column(Integer)
    destination_port = Column(Integer, index=True)
    protocol         = Column(String(10))
    attack_type      = Column(String(30), nullable=False, index=True)
    severity         = Column(String(10), nullable=False, index=True)
    confidence_score = Column(Float, nullable=False)
    ml_model         = Column(String(30), default="RandomForest")
    packet_size      = Column(Integer)
    byte_rate        = Column(Float)
    packet_rate      = Column(Float)
    is_resolved      = Column(Boolean, default=False)
    resolved_at      = Column(DateTime(timezone=True), nullable=True)
    notes            = Column(Text, nullable=True)

    packet = relationship("NetworkPacket", back_populates="threat")
    alerts = relationship("Alert", back_populates="threat")


class Alert(Base):
    __tablename__ = "alerts"

    id         = Column(Integer, primary_key=True, index=True)
    threat_id  = Column(Integer, ForeignKey("threats.id"), nullable=True)
    timestamp  = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    alert_type = Column(String(20), default="ui")
    message    = Column(Text, nullable=False)
    severity   = Column(String(10), nullable=False)
    is_read    = Column(Boolean, default=False, index=True)
    is_sent    = Column(Boolean, default=False)

    threat = relationship("Threat", back_populates="alerts")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, ForeignKey("users.id"), nullable=True)
    action     = Column(String(100), nullable=False)
    resource   = Column(String(100), nullable=True)
    ip_address = Column(String(45), nullable=True)
    timestamp  = Column(DateTime(timezone=True), server_default=func.now())
    details    = Column(Text, nullable=True)

    user = relationship("User", back_populates="audit_logs")
