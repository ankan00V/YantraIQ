# Copyright (c) 2026 Ankan Ghosh
# All rights reserved.

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional
from datetime import datetime
from .. import models, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/bookings", tags=["bookings"])


def check_booking_conflict(
    db: Session,
    asset_id: int,
    start_time: datetime,
    end_time: datetime,
    exclude_booking_id: Optional[int] = None
) -> bool:
    """Check if there's a conflicting booking for the given time range"""
    query = db.query(models.ResourceBooking).filter(
        models.ResourceBooking.asset_id == asset_id,
        models.ResourceBooking.status.in_([models.BookingStatus.APPROVED, models.BookingStatus.PENDING]),
        or_(
            and_(
                models.ResourceBooking.start_time <= start_time,
                models.ResourceBooking.end_time > start_time
            ),
            and_(
                models.ResourceBooking.start_time < end_time,
                models.ResourceBooking.end_time >= end_time
            ),
            and_(
                models.ResourceBooking.start_time >= start_time,
                models.ResourceBooking.end_time <= end_time
            )
        )
    )
    
    if exclude_booking_id:
        query = query.filter(models.ResourceBooking.id != exclude_booking_id)
    
    return query.first() is not None


@router.post("", response_model=schemas.ResourceBookingResponse, status_code=status.HTTP_201_CREATED)
def create_booking(
    booking: schemas.ResourceBookingCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # Check if asset exists and is bookable
    asset = db.query(models.Asset).filter(models.Asset.id == booking.asset_id).first()
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    if not bool(asset.is_bookable):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This asset is not available for booking"
        )
    
    # Check for conflicts
    if check_booking_conflict(db, booking.asset_id, booking.start_time, booking.end_time):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This time slot is already booked"
        )
    
    db_booking = models.ResourceBooking(
        **booking.model_dump(),
        user_id=current_user.id
    )
    db.add(db_booking)
    db.commit()
    db.refresh(db_booking)
    return db_booking


@router.get("", response_model=List[schemas.ResourceBookingResponse])
def list_bookings(
    skip: int = 0,
    limit: int = 100,
    asset_id: Optional[int] = None,
    status: Optional[models.BookingStatus] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    query = db.query(models.ResourceBooking)
    
    # Non-admin users only see their own bookings
    if current_user.role not in [models.UserRole.ADMIN, models.UserRole.MANAGER]:
        query = query.filter(models.ResourceBooking.user_id == current_user.id)
    
    if asset_id:
        query = query.filter(models.ResourceBooking.asset_id == asset_id)
    if status:
        query = query.filter(models.ResourceBooking.status == status)
    if start_date:
        query = query.filter(models.ResourceBooking.end_time >= start_date)
    if end_date:
        query = query.filter(models.ResourceBooking.start_time <= end_date)
    
    bookings = query.order_by(models.ResourceBooking.start_time.desc()).offset(skip).limit(limit).all()
    return bookings


@router.get("/{booking_id}", response_model=schemas.ResourceBookingResponse)
def get_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    booking = db.query(models.ResourceBooking).filter(models.ResourceBooking.id == booking_id).first()
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    # Check permissions
    if current_user.role not in [models.UserRole.ADMIN, models.UserRole.MANAGER] and booking.user_id != current_user.id:  # type: ignore
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this booking"
        )
    
    return booking


@router.put("/{booking_id}", response_model=schemas.ResourceBookingResponse)
def update_booking(
    booking_id: int,
    booking_update: schemas.ResourceBookingUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    db_booking = db.query(models.ResourceBooking).filter(models.ResourceBooking.id == booking_id).first()
    if not db_booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    # Check permissions
    if current_user.role not in [models.UserRole.ADMIN, models.UserRole.MANAGER] and db_booking.user_id != current_user.id:  # type: ignore
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this booking"
        )
    
    update_data = booking_update.model_dump(exclude_unset=True)
    
    # If updating time, check for conflicts
    new_start = update_data.get('start_time', db_booking.start_time)
    new_end = update_data.get('end_time', db_booking.end_time)
    
    if 'start_time' in update_data or 'end_time' in update_data:
        if check_booking_conflict(db, db_booking.asset_id, new_start, new_end, exclude_booking_id=booking_id):  # type: ignore
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This time slot is already booked"
            )
    
    for field, value in update_data.items():
        setattr(db_booking, field, value)
    
    db.commit()
    db.refresh(db_booking)
    return db_booking


@router.post("/{booking_id}/approve", response_model=schemas.ResourceBookingResponse)
def approve_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([models.UserRole.ADMIN, models.UserRole.MANAGER]))
):
    db_booking = db.query(models.ResourceBooking).filter(models.ResourceBooking.id == booking_id).first()
    if not db_booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    setattr(db_booking, 'status', models.BookingStatus.APPROVED)
    setattr(db_booking, 'approved_by_id', current_user.id)
    db.commit()
    db.refresh(db_booking)
    return db_booking


@router.post("/{booking_id}/reject", response_model=schemas.ResourceBookingResponse)
def reject_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([models.UserRole.ADMIN, models.UserRole.MANAGER]))
):
    db_booking = db.query(models.ResourceBooking).filter(models.ResourceBooking.id == booking_id).first()
    if not db_booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    setattr(db_booking, 'status', models.BookingStatus.REJECTED)
    setattr(db_booking, 'approved_by_id', current_user.id)
    db.commit()
    db.refresh(db_booking)
    return db_booking


@router.delete("/{booking_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    db_booking = db.query(models.ResourceBooking).filter(models.ResourceBooking.id == booking_id).first()
    if not db_booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    # Check permissions
    if current_user.role not in [models.UserRole.ADMIN, models.UserRole.MANAGER] and db_booking.user_id != current_user.id:  # type: ignore
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this booking"
        )
    
    db.delete(db_booking)
    db.commit()
    return None

