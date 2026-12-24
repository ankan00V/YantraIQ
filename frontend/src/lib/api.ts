// Copyright (c) 2026 Ankan Ghosh
// All rights reserved.

import axios from 'axios';
import type {
  Asset,
  MaintenanceRecord,
  ResourceBooking,
  DashboardStats,
  AssetHealthOverview,
  UtilizationStats,
  User,
  LoginCredentials,
  AuthToken,
  UsageLog,
} from './types';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: `${API_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth API
export const authApi = {
  login: async (email: string, password: string): Promise<{ access_token: string; token_type: string; user: User }> => {
    const formData = new URLSearchParams();
    formData.append('username', email);
    formData.append('password', password);
    
    const response = await api.post<{ access_token: string; token_type: string }>('/auth/login', formData, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    });
    
    // Get user info after login
    const token = response.data.access_token;
    const userResponse = await api.get<User>('/auth/me', {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    });
    
    return {
      ...response.data,
      user: userResponse.data
    };
  },
  
  getCurrentUser: async (): Promise<User> => {
    const response = await api.get<User>('/auth/me');
    return response.data;
  },
};

// Assets API
export const assetsApi = {
  list: async (params?: {
    skip?: number;
    limit?: number;
    category?: string;
    status?: string;
    risk_level?: string;
    department?: string;
    search?: string;
  }): Promise<Asset[]> => {
    const response = await api.get<Asset[]>('/assets', { params });
    return response.data;
  },
  
  get: async (id: number): Promise<Asset> => {
    const response = await api.get<Asset>(`/assets/${id}`);
    return response.data;
  },
  
  create: async (data: Partial<Asset>): Promise<Asset> => {
    const response = await api.post<Asset>('/assets', data);
    return response.data;
  },
  
  update: async (id: number, data: Partial<Asset>): Promise<Asset> => {
    const response = await api.put<Asset>(`/assets/${id}`, data);
    return response.data;
  },
  
  delete: async (id: number): Promise<void> => {
    await api.delete(`/assets/${id}`);
  },
  
  getMaintenanceHistory: async (id: number): Promise<MaintenanceRecord[]> => {
    const response = await api.get<MaintenanceRecord[]>(`/assets/${id}/maintenance`);
    return response.data;
  },
  
  getUsageLogs: async (id: number, params?: { limit?: number }): Promise<UsageLog[]> => {
    const response = await api.get<UsageLog[]>(`/assets/${id}/usage`, { params });
    return response.data;
  },
};

// Maintenance API
export const maintenanceApi = {
  list: async (params?: {
    skip?: number;
    limit?: number;
    asset_id?: number;
    status?: string;
    technician_id?: number;
  }): Promise<MaintenanceRecord[]> => {
    const response = await api.get<MaintenanceRecord[]>('/maintenance', { params });
    return response.data;
  },
  
  get: async (id: number): Promise<MaintenanceRecord> => {
    const response = await api.get<MaintenanceRecord>(`/maintenance/${id}`);
    return response.data;
  },
  
  create: async (data: Partial<MaintenanceRecord>): Promise<MaintenanceRecord> => {
    const response = await api.post<MaintenanceRecord>('/maintenance', data);
    return response.data;
  },
  
  update: async (id: number, data: Partial<MaintenanceRecord>): Promise<MaintenanceRecord> => {
    const response = await api.put<MaintenanceRecord>(`/maintenance/${id}`, data);
    return response.data;
  },
  
  delete: async (id: number): Promise<void> => {
    await api.delete(`/maintenance/${id}`);
  },
};

// Bookings API
export const bookingsApi = {
  list: async (params?: {
    skip?: number;
    limit?: number;
    asset_id?: number;
    status?: string;
    start_date?: string;
    end_date?: string;
  }): Promise<ResourceBooking[]> => {
    const response = await api.get<ResourceBooking[]>('/bookings', { params });
    return response.data;
  },
  
  get: async (id: number): Promise<ResourceBooking> => {
    const response = await api.get<ResourceBooking>(`/bookings/${id}`);
    return response.data;
  },
  
  create: async (data: Partial<ResourceBooking>): Promise<ResourceBooking> => {
    const response = await api.post<ResourceBooking>('/bookings', data);
    return response.data;
  },
  
  update: async (id: number, data: Partial<ResourceBooking>): Promise<ResourceBooking> => {
    const response = await api.put<ResourceBooking>(`/bookings/${id}`, data);
    return response.data;
  },
  
  approve: async (id: number): Promise<ResourceBooking> => {
    const response = await api.post<ResourceBooking>(`/bookings/${id}/approve`);
    return response.data;
  },
  
  reject: async (id: number): Promise<ResourceBooking> => {
    const response = await api.post<ResourceBooking>(`/bookings/${id}/reject`);
    return response.data;
  },
  
  delete: async (id: number): Promise<void> => {
    await api.delete(`/bookings/${id}`);
  },
};

// Dashboard API
export const dashboardApi = {
  getStats: async (): Promise<DashboardStats> => {
    const response = await api.get<DashboardStats>('/dashboard/stats');
    return response.data;
  },
  
  getHealthOverview: async (): Promise<AssetHealthOverview> => {
    const response = await api.get<AssetHealthOverview>('/dashboard/health-overview');
    return response.data;
  },
  
  getUtilization: async (): Promise<UtilizationStats[]> => {
    const response = await api.get<UtilizationStats[]>('/dashboard/utilization');
    return response.data;
  },
};

export default api;

