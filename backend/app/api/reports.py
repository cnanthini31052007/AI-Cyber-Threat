from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import User
from app.services import threat_service

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/attack-distribution")
async def attack_distribution(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return threat_service.get_attack_distribution(db)


@router.get("/trend")
async def threat_trend(
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return threat_service.get_threat_trend(db, days)


@router.get("/top-ips")
async def top_source_ips(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return threat_service.get_top_ips(db, limit)


@router.get("/top-ports")
async def top_destination_ports(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return threat_service.get_top_ports(db, limit)
