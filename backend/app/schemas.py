# Copyright (c) 2026 Ankan Ghosh
# All rights reserved.

from pydantic import BaseModel, EmailStr, Field, validator
from datetime import datetime
from typing import Optional, List
from .models import UserRole, AssetStatus, RiskLevel, BookingStatus


# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    role: UserRole
    department: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserResponse(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Location Schemas
class LocationBase(BaseModel):
    name: str
    building: Optional[str] = None
    floor: Optional[str] = None
    description: Optional[str] = None


class LocationCreate(LocationBase):
    pass


class LocationResponse(LocationBase):
    id: int

    class Config:
        from_attributes = True


# Asset Schemas
class AssetBase(BaseModel):
    name: str
    category: str
    serial_number: str
    location_id: Optional[int] = None
    department: Optional[str] = None
    status: AssetStatus = AssetStatus.ACTIVE
    purchase_date: Optional[datetime] = None
    warranty_expiry: Optional[datetime] = None
    current_value: Optional[float] = None
    condition_score: float = Field(default=100.0, ge=0, le=100)
    is_bookable: bool = False


class AssetCreate(AssetBase):
    pass


class AssetUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    location_id: Optional[int] = None
    department: Optional[str] = None
    status: Optional[AssetStatus] = None
    current_value: Optional[float] = None
    condition_score: Optional[float] = Field(None, ge=0, le=100)
    is_bookable: Optional[bool] = None


class AssetResponse(AssetBase):
    id: int
    risk_level: RiskLevel
    predicted_failure_date: Optional[datetime] = None
    qr_code_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    location: Optional[LocationResponse] = None

    class Config:
        from_attributes = True


class AssetListResponse(BaseModel):
    id: int
    name: str
    category: str
    serial_number: str
    status: AssetStatus
    condition_score: float
    risk_level: RiskLevel
    department: Optional[str] = None
    location: Optional[LocationResponse] = None

    class Config:
        from_attributes = True


# Maintenance Record Schemas
class MaintenanceRecordBase(BaseModel):
    asset_id: int
    maintenance_type: str
    description: Optional[str] = None
    scheduled_date: datetime
    cost: float = 0.0
    status: str = "scheduled"


class MaintenanceRecordCreate(MaintenanceRecordBase):
    technician_id: Optional[int] = None


class MaintenanceRecordUpdate(BaseModel):
    maintenance_type: Optional[str] = None
    description: Optional[str] = None
    scheduled_date: Optional[datetime] = None
    completed_date: Optional[datetime] = None
    cost: Optional[float] = None
    status: Optional[str] = None
    notes: Optional[str] = None


class MaintenanceRecordResponse(MaintenanceRecordBase):
    id: int
    technician_id: Optional[int] = None
    completed_date: Optional[datetime] = None
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Usage Log Schemas
class UsageLogBase(BaseModel):
    asset_id: int
    runtime_hours: float = 0.0
    cycles: int = 0
    temperature: Optional[float] = None
    vibration: Optional[float] = None
    notes: Optional[str] = None


class UsageLogCreate(UsageLogBase):
    pass


class UsageLogResponse(UsageLogBase):
    id: int
    timestamp: datetime

    class Config:
        from_attributes = True


# Resource Booking Schemas
class ResourceBookingBase(BaseModel):
    asset_id: int
    start_time: datetime
    end_time: datetime
    purpose: Optional[str] = None

    @validator('end_time')
    def end_after_start(cls, v, values):
        if 'start_time' in values and v <= values['start_time']:
            raise ValueError('end_time must be after start_time')
        return v


class ResourceBookingCreate(ResourceBookingBase):
    pass


class ResourceBookingUpdate(BaseModel):
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    purpose: Optional[str] = None
    status: Optional[BookingStatus] = None


class ResourceBookingResponse(ResourceBookingBase):
    id: int
    user_id: int
    status: BookingStatus
    approved_by_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Dashboard Schemas
class DashboardStats(BaseModel):
    total_assets: int
    active_assets: int
    in_maintenance: int
    high_risk_assets: int
    upcoming_maintenance: int
    total_bookings_today: int
    average_condition_score: float
    total_asset_value: float


class AssetHealthOverview(BaseModel):
    low_risk: int
    medium_risk: int
    high_risk: int


class UtilizationStats(BaseModel):
    category: str
    total: int
    in_use: int
    utilization_percentage: float


# Auth Schemas
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: Optional[str] = None

