# Copyright (c) 2026 Ankan Ghosh
# All rights reserved.

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from datetime import datetime, timedelta
from typing import List
from .. import models, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/stats", response_model=schemas.DashboardStats)
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    total_assets = db.query(func.count(models.Asset.id)).scalar() or 0
    
    active_assets = db.query(func.count(models.Asset.id)).filter(
        models.Asset.status == models.AssetStatus.ACTIVE
    ).scalar() or 0
    
    in_maintenance = db.query(func.count(models.Asset.id)).filter(
        models.Asset.status == models.AssetStatus.IN_MAINTENANCE
    ).scalar() or 0
    
    high_risk_assets = db.query(func.count(models.Asset.id)).filter(
        models.Asset.risk_level == models.RiskLevel.HIGH
    ).scalar() or 0
    
    # Upcoming maintenance in next 7 days
    next_week = datetime.utcnow() + timedelta(days=7)
    upcoming_maintenance = db.query(func.count(models.MaintenanceRecord.id)).filter(
        models.MaintenanceRecord.scheduled_date <= next_week,
        models.MaintenanceRecord.scheduled_date >= datetime.utcnow(),
        models.MaintenanceRecord.status == "scheduled"
    ).scalar() or 0
    
    # Bookings today
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)
    total_bookings_today = db.query(func.count(models.ResourceBooking.id)).filter(
        models.ResourceBooking.start_time >= today_start,
        models.ResourceBooking.start_time < today_end
    ).scalar() or 0
    
    # Average condition score
    avg_condition = db.query(func.avg(models.Asset.condition_score)).scalar() or 0.0
    
    # Total asset value
    total_value = db.query(func.sum(models.Asset.current_value)).filter(
        models.Asset.current_value.isnot(None)
    ).scalar() or 0.0
    
    return schemas.DashboardStats(
        total_assets=total_assets,
        active_assets=active_assets,
        in_maintenance=in_maintenance,
        high_risk_assets=high_risk_assets,
        upcoming_maintenance=upcoming_maintenance,
        total_bookings_today=total_bookings_today,
        average_condition_score=float(avg_condition),
        total_asset_value=float(total_value)
    )


@router.get("/health-overview", response_model=schemas.AssetHealthOverview)
def get_health_overview(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    low_risk = db.query(func.count(models.Asset.id)).filter(
        models.Asset.risk_level == models.RiskLevel.LOW
    ).scalar() or 0
    
    medium_risk = db.query(func.count(models.Asset.id)).filter(
        models.Asset.risk_level == models.RiskLevel.MEDIUM
    ).scalar() or 0
    
    high_risk = db.query(func.count(models.Asset.id)).filter(
        models.Asset.risk_level == models.RiskLevel.HIGH
    ).scalar() or 0
    
    return schemas.AssetHealthOverview(
        low_risk=low_risk,
        medium_risk=medium_risk,
        high_risk=high_risk
    )


@router.get("/utilization", response_model=List[schemas.UtilizationStats])
def get_utilization_stats(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # Get asset counts by category
    categories = db.query(
        models.Asset.category,
        func.count(models.Asset.id).label('total'),
        func.sum(
            case(
                (models.Asset.status == models.AssetStatus.ACTIVE, 1),
                else_=0
            )
        ).label('in_use')
    ).group_by(models.Asset.category).all()
    
    results = []
    for cat in categories:
        total = cat.total or 0
        in_use = cat.in_use or 0
        utilization = (in_use / total * 100) if total > 0 else 0.0
        results.append(schemas.UtilizationStats(
            category=cat.category,
            total=total,
            in_use=in_use,
            utilization_percentage=round(utilization, 2)
        ))
    
    return results

