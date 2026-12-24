# Copyright (c) 2026 Ankan Ghosh
# All rights reserved.

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from typing import List, Optional
from datetime import datetime
from .. import models, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/assets", tags=["assets"])


@router.post("", response_model=schemas.AssetResponse, status_code=status.HTTP_201_CREATED)
def create_asset(
    asset: schemas.AssetCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([models.UserRole.ADMIN, models.UserRole.MANAGER]))
):
    # Check if serial number already exists
    existing = db.query(models.Asset).filter(models.Asset.serial_number == asset.serial_number).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Asset with this serial number already exists"
        )
    
    db_asset = models.Asset(**asset.model_dump())
    db.add(db_asset)
    db.commit()
    db.refresh(db_asset)
    return db_asset


@router.get("", response_model=List[schemas.AssetListResponse])
def list_assets(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    status: Optional[models.AssetStatus] = None,
    risk_level: Optional[models.RiskLevel] = None,
    department: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    query = db.query(models.Asset)
    
    if category:
        query = query.filter(models.Asset.category == category)
    if status:
        query = query.filter(models.Asset.status == status)
    if risk_level:
        query = query.filter(models.Asset.risk_level == risk_level)
    if department:
        query = query.filter(models.Asset.department == department)
    if search:
        query = query.filter(
            or_(
                models.Asset.name.ilike(f"%{search}%"),
                models.Asset.serial_number.ilike(f"%{search}%")
            )
        )
    
    assets = query.offset(skip).limit(limit).all()
    return assets


@router.get("/{asset_id}", response_model=schemas.AssetResponse)
def get_asset(
    asset_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    return asset


@router.put("/{asset_id}", response_model=schemas.AssetResponse)
def update_asset(
    asset_id: int,
    asset_update: schemas.AssetUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([models.UserRole.ADMIN, models.UserRole.MANAGER]))
):
    db_asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
    if not db_asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    update_data = asset_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_asset, field, value)
    
    setattr(db_asset, 'updated_at', datetime.utcnow())
    db.commit()
    db.refresh(db_asset)
    return db_asset


@router.delete("/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_asset(
    asset_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([models.UserRole.ADMIN]))
):
    db_asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
    if not db_asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    db.delete(db_asset)
    db.commit()
    return None


@router.get("/{asset_id}/maintenance", response_model=List[schemas.MaintenanceRecordResponse])
def get_asset_maintenance_history(
    asset_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    records = db.query(models.MaintenanceRecord).filter(
        models.MaintenanceRecord.asset_id == asset_id
    ).order_by(models.MaintenanceRecord.scheduled_date.desc()).all()
    
    return records


@router.get("/{asset_id}/usage", response_model=List[schemas.UsageLogResponse])
def get_asset_usage_logs(
    asset_id: int,
    limit: int = Query(default=100, le=1000),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    logs = db.query(models.UsageLog).filter(
        models.UsageLog.asset_id == asset_id
    ).order_by(models.UsageLog.timestamp.desc()).limit(limit).all()
    
    return logs

