from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import User, Alert

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get("")
async def list_alerts(
    page:      int  = Query(1, ge=1),
    page_size: int  = Query(20, ge=1, le=100),
    unread_only: bool = Query(False),
    db:        Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Alert)
    if unread_only:
        query = query.filter(Alert.is_read == False)

    total = query.count()
    items = query.order_by(desc(Alert.timestamp)).offset((page - 1) * page_size).limit(page_size).all()

    return {
        "items":       [{"id": a.id, "threat_id": a.threat_id, "timestamp": a.timestamp.isoformat(),
                          "alert_type": a.alert_type, "message": a.message, "severity": a.severity,
                          "is_read": a.is_read} for a in items],
        "total":       total,
        "unread_count": db.query(Alert).filter(Alert.is_read == False).count(),
    }


@router.patch("/{alert_id}/read")
async def mark_read(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if alert:
        alert.is_read = True
        db.commit()
    return {"message": "Alert marked as read"}


@router.patch("/mark-all-read")
async def mark_all_read(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db.query(Alert).filter(Alert.is_read == False).update({"is_read": True})
    db.commit()
    return {"message": "All alerts marked as read"}
