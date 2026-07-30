from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import User
from app.schemas.schemas import DashboardStats
from app.services import threat_service

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStats)
async def get_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return threat_service.get_dashboard_stats(db)


@router.post("/simulate")
async def trigger_simulation(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Manually trigger one packet simulation + classification."""
    result = threat_service.simulate_and_classify(db)
    return {"result": result or {"attack_type": "Normal", "severity": "Low"}}
