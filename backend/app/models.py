# Copyright (c) 2026 Ankan Ghosh
# All rights reserved.

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum, Boolean, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .database import Base


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    TECHNICIAN = "technician"
    EMPLOYEE = "employee"


class AssetStatus(str, enum.Enum):
    ACTIVE = "active"
    IN_MAINTENANCE = "in_maintenance"
    RETIRED = "retired"


class RiskLevel(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class BookingStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    COMPLETED = "completed"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.EMPLOYEE)
    department = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    bookings = relationship("ResourceBooking", foreign_keys="ResourceBooking.user_id", back_populates="user")


class Location(Base):
    __tablename__ = "locations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    building = Column(String)
    floor = Column(String)
    description = Column(Text)
    
    assets = relationship("Asset", back_populates="location")


class Asset(Base):
    __tablename__ = "assets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    category = Column(String, nullable=False, index=True)
    serial_number = Column(String, unique=True, nullable=False)
    location_id = Column(Integer, ForeignKey("locations.id"))
    department = Column(String)
    status = Column(Enum(AssetStatus), nullable=False, default=AssetStatus.ACTIVE)
    purchase_date = Column(DateTime)
    warranty_expiry = Column(DateTime)
    current_value = Column(Float)
    condition_score = Column(Float, default=100.0)  # 0-100
    risk_level = Column(Enum(RiskLevel), default=RiskLevel.LOW)
    predicted_failure_date = Column(DateTime, nullable=True)
    qr_code_path = Column(String, nullable=True)
    is_bookable = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    location = relationship("Location", back_populates="assets")
    maintenance_records = relationship("MaintenanceRecord", back_populates="asset", cascade="all, delete-orphan")
    usage_logs = relationship("UsageLog", back_populates="asset", cascade="all, delete-orphan")
    bookings = relationship("ResourceBooking", back_populates="asset")


class MaintenanceRecord(Base):
    __tablename__ = "maintenance_records"

    id = Column(Integer, primary_key=True, index=True)
    asset_id = Column(Integer, ForeignKey("assets.id"), nullable=False)
    technician_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    maintenance_type = Column(String, nullable=False)  # preventive, corrective, predictive
    description = Column(Text)
    scheduled_date = Column(DateTime, nullable=False)
    completed_date = Column(DateTime, nullable=True)
    cost = Column(Float, default=0.0)
    status = Column(String, default="scheduled")  # scheduled, in_progress, completed, cancelled
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    asset = relationship("Asset", back_populates="maintenance_records")
    technician = relationship("User")


class UsageLog(Base):
    __tablename__ = "usage_logs"

    id = Column(Integer, primary_key=True, index=True)
    asset_id = Column(Integer, ForeignKey("assets.id"), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    runtime_hours = Column(Float, default=0.0)
    cycles = Column(Integer, default=0)
    temperature = Column(Float, nullable=True)  # stress proxy
    vibration = Column(Float, nullable=True)  # stress proxy
    notes = Column(Text)
    
    asset = relationship("Asset", back_populates="usage_logs")


class ResourceBooking(Base):
    __tablename__ = "resource_bookings"

    id = Column(Integer, primary_key=True, index=True)
    asset_id = Column(Integer, ForeignKey("assets.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    start_time = Column(DateTime, nullable=False, index=True)
    end_time = Column(DateTime, nullable=False, index=True)
    purpose = Column(Text)
    status = Column(Enum(BookingStatus), default=BookingStatus.PENDING)
    approved_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    asset = relationship("Asset", back_populates="bookings")
    user = relationship("User", foreign_keys=[user_id], back_populates="bookings")
    approved_by = relationship("User", foreign_keys=[approved_by_id])

