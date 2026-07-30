from fastapi import APIRouter, Depends, Query
from typing import Optional
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import User
from app.schemas.schemas import ThreatListResponse, PredictionResult, PacketInput
from app.services import threat_service
from app.ml.predictor import predictor

router = APIRouter(prefix="/threats", tags=["Threats"])


@router.get("", response_model=ThreatListResponse)
async def list_threats(
    page:        int           = Query(1, ge=1),
    page_size:   int           = Query(20, ge=1, le=100),
    attack_type: Optional[str] = Query(None),
    severity:    Optional[str] = Query(None),
    search:      Optional[str] = Query(None),
    db:          Session       = Depends(get_db),
    current_user: User         = Depends(get_current_user)
):
    return threat_service.get_threats_paginated(db, page, page_size, attack_type, severity, search)


@router.post("/predict", response_model=PredictionResult)
async def predict_packet(
    packet: PacketInput,
    current_user: User = Depends(get_current_user)
):
    """Submit a packet for immediate ML classification."""
    result = predictor.predict(packet.model_dump())
    return PredictionResult(**result)


@router.patch("/{threat_id}/resolve")
async def resolve_threat(
    threat_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    from app.models.models import Threat
    from datetime import datetime
    threat = db.query(Threat).filter(Threat.id == threat_id).first()
    if not threat:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Threat not found")
    threat.is_resolved = True
    threat.resolved_at = datetime.utcnow()
    db.commit()
    return {"message": "Threat marked as resolved"}
