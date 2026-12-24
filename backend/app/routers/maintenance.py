# Copyright (c) 2026 Ankan Ghosh
# All rights reserved.

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from .. import models, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/maintenance", tags=["maintenance"])


@router.post("", response_model=schemas.MaintenanceRecordResponse, status_code=status.HTTP_201_CREATED)
def create_maintenance_record(
    record: schemas.MaintenanceRecordCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([models.UserRole.ADMIN, models.UserRole.MANAGER, models.UserRole.TECHNICIAN]))
):
    # Verify asset exists
    asset = db.query(models.Asset).filter(models.Asset.id == record.asset_id).first()
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    db_record = models.MaintenanceRecord(**record.model_dump())
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record


@router.get("", response_model=List[schemas.MaintenanceRecordResponse])
def list_maintenance_records(
    skip: int = 0,
    limit: int = 100,
    asset_id: Optional[int] = None,
    status: Optional[str] = None,
    technician_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    query = db.query(models.MaintenanceRecord)
    
    # Technicians only see their assigned records
    if current_user.role == models.UserRole.TECHNICIAN:  # type: ignore
        query = query.filter(models.MaintenanceRecord.technician_id == current_user.id)
    elif technician_id:
        query = query.filter(models.MaintenanceRecord.technician_id == technician_id)
    
    if asset_id:
        query = query.filter(models.MaintenanceRecord.asset_id == asset_id)
    if status:
        query = query.filter(models.MaintenanceRecord.status == status)
    
    records = query.order_by(models.MaintenanceRecord.scheduled_date.desc()).offset(skip).limit(limit).all()
    return records


@router.get("/{record_id}", response_model=schemas.MaintenanceRecordResponse)
def get_maintenance_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    record = db.query(models.MaintenanceRecord).filter(models.MaintenanceRecord.id == record_id).first()
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Maintenance record not found"
        )
    
    # Technicians can only view their own records
    if current_user.role == models.UserRole.TECHNICIAN and record.technician_id != current_user.id:  # type: ignore
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this record"
        )
    
    return record


@router.put("/{record_id}", response_model=schemas.MaintenanceRecordResponse)
def update_maintenance_record(
    record_id: int,
    record_update: schemas.MaintenanceRecordUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([models.UserRole.ADMIN, models.UserRole.MANAGER, models.UserRole.TECHNICIAN]))
):
    db_record = db.query(models.MaintenanceRecord).filter(models.MaintenanceRecord.id == record_id).first()
    if not db_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Maintenance record not found"
        )
    
    # Technicians can only update their own records
    if current_user.role == models.UserRole.TECHNICIAN and db_record.technician_id != current_user.id:  # type: ignore
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this record"
        )
    
    update_data = record_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_record, field, value)
    
    db.commit()
    db.refresh(db_record)
    return db_record


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_maintenance_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([models.UserRole.ADMIN, models.UserRole.MANAGER]))
):
    db_record = db.query(models.MaintenanceRecord).filter(models.MaintenanceRecord.id == record_id).first()
    if not db_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Maintenance record not found"
        )
    
    db.delete(db_record)
    db.commit()
    return None

