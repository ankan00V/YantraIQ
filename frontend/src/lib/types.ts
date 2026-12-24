// Copyright (c) 2026 Ankan Ghosh
// All rights reserved.

export enum UserRole {
  ADMIN = "admin",
  MANAGER = "manager",
  TECHNICIAN = "technician",
  EMPLOYEE = "employee",
}

export enum AssetStatus {
  ACTIVE = "active",
  IN_MAINTENANCE = "in_maintenance",
  RETIRED = "retired",
}

export enum RiskLevel {
  LOW = "low",
  MEDIUM = "medium",
  HIGH = "high",
}

export enum BookingStatus {
  PENDING = "pending",
  APPROVED = "approved",
  REJECTED = "rejected",
  COMPLETED = "completed",
}

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  department?: string;
  created_at: string;
}

export interface Location {
  id: number;
  name: string;
  building?: string;
  floor?: string;
  description?: string;
}

export interface Asset {
  id: number;
  name: string;
  category: string;
  serial_number: string;
  location_id?: number;
  department?: string;
  status: AssetStatus;
  purchase_date?: string;
  warranty_expiry?: string;
  current_value?: number;
  condition_score: number;
  risk_level: RiskLevel;
  predicted_failure_date?: string;
  qr_code_path?: string;
  is_bookable: boolean;
  created_at: string;
  updated_at: string;
  location?: Location;
}

export interface MaintenanceRecord {
  id: number;
  asset_id: number;
  technician_id?: number;
  maintenance_type: string;
  description?: string;
  scheduled_date: string;
  completed_date?: string;
  cost: number;
  status: string;
  notes?: string;
  created_at: string;
}

export interface UsageLog {
  id: number;
  asset_id: number;
  timestamp: string;
  runtime_hours: number;
  cycles: number;
  temperature?: number;
  vibration?: number;
  notes?: string;
}

export interface ResourceBooking {
  id: number;
  asset_id: number;
  user_id: number;
  start_time: string;
  end_time: string;
  purpose?: string;
  status: BookingStatus;
  approved_by_id?: number;
  created_at: string;
}

export interface DashboardStats {
  total_assets: number;
  active_assets: number;
  in_maintenance: number;
  high_risk_assets: number;
  upcoming_maintenance: number;
  total_bookings_today: number;
  average_condition_score: number;
  total_asset_value: number;
}

export interface AssetHealthOverview {
  low_risk: number;
  medium_risk: number;
  high_risk: number;
}

export interface UtilizationStats {
  category: string;
  total: number;
  in_use: number;
  utilization_percentage: number;
}

export interface LoginCredentials {
  username: string;
  password: string;
}

export interface AuthToken {
  access_token: string;
  token_type: string;
}

