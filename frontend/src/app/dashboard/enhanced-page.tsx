// Copyright (c) 2026 Ankan Ghosh
// All rights reserved.

'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '@/lib/store';
import { dashboardApi, assetsApi } from '@/lib/api';
import type { DashboardStats, AssetHealthOverview, Asset } from '@/lib/types';
import { getRiskBadgeClass } from '@/lib/utils';

export default function EnhancedDashboardPage() {
  const router = useRouter();
  const { user, isAuthenticated } = useAuthStore();
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [healthOverview, setHealthOverview] = useState<AssetHealthOverview | null>(null);
  const [highRiskAssets, setHighRiskAssets] = useState<Asset[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<Asset[]>([]);
  const [searching, setSearching] = useState(false);
  const [loading, setLoading] = useState(true);
  const [notifications, setNotifications] = useState<number>(0);
  const [ws, setWs] = useState<WebSocket | null>(null);

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push('/login');
      return;
    }

    loadDashboardData();
    connectWebSocket();
  }, []);

  const loadDashboardData = async () => {
    try {
      const [statsData, healthData, assetsData] = await Promise.all([
        dashboardApi.getStats(),
        dashboardApi.getHealthOverview(),
        assetsApi.list({ risk_level: 'high', limit: 10 })
      ]);

      setStats(statsData);
      setHealthOverview(healthData);
      setHighRiskAssets(assetsData);
    } catch (error) {
      console.error('Failed to load dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  const connectWebSocket = () => {
    const websocket = new WebSocket('ws://localhost:8000/ws');
    
    websocket.onopen = () => {
      console.log('WebSocket connected');
    };

    websocket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      
      // Update notifications count
      if (data.type === 'risk_alert' || data.type === 'maintenance_alert') {
        setNotifications(prev => prev + 1);
      }
      
      // Refresh dashboard on updates
      if (data.type === 'dashboard_update') {
        loadDashboardData();
      }
    };

    setWs(websocket);

    return () => {
      websocket.close();
    };
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) {
      setSearchResults([]);
      return;
    }

    setSearching(true);
    try {
      const response = await fetch(
        `http://localhost:8000/api/search?q=${encodeURIComponent(searchQuery)}`,
        {
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('token')}`
          }
        }
      );
      const results = await response.json();
      setSearchResults(results);
    } catch (error) {
      console.error('Search failed:', error);
    } finally {
      setSearching(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="text-foreground">Loading dashboard...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b border-border">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <span className="font-devanagari font-semibold text-xl text-foreground">यंत्र</span>
              <span
                className="font-general font-semibold text-xl bg-clip-text text-transparent"
                style={{
                  backgroundImage: 'linear-gradient(to left, #6366f1, #a855f7, #fcd34d)',
                }}
              >
                IQ
              </span>
            </div>
            
            <div className="flex items-center gap-4">
              {/* WebSocket Status */}
              <div className="flex items-center gap-2 text-sm">
                <div className={`w-2 h-2 rounded-full ${ws?.readyState === WebSocket.OPEN ? 'bg-green-400 pulse-subtle' : 'bg-gray-400'}`} />
                <span className="text-foreground/70">Live</span>
              </div>

              {/* Notifications Bell */}
              <button
                onClick={() => router.push('/notifications')}
                className="relative p-2 rounded-lg hover:bg-foreground/10 transition-colors"
              >
                <span className="text-xl">🔔</span>
                {notifications > 0 && (
                  <span className="absolute -top-1 -right-1 w-5 h-5 bg-red-500 text-white text-xs rounded-full flex items-center justify-center">
                    {notifications > 9 ? '9+' : notifications}
                  </span>
                )}
              </button>

              <span className="text-foreground/70 text-sm">{user?.full_name}</span>
              <span className="text-foreground/50 text-sm">{user?.role}</span>
            </div>
          </div>

          {/* Search Bar */}
          <div className="flex gap-2">
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
              placeholder="Try: 'show me high risk assets' or 'find pumps in Building 2'"
              className="flex-1 px-4 py-2 rounded-lg bg-background/50 border border-foreground/10 text-foreground placeholder:text-foreground/40 focus:outline-none focus:border-foreground/30 transition-colors"
            />
            <button
              onClick={handleSearch}
              disabled={searching}
              className="px-6 py-2 rounded-lg bg-gradient-to-r from-indigo-500 via-purple-500 to-amber-400 text-white font-semibold hover:opacity-90 transition-opacity disabled:opacity-50"
            >
              {searching ? 'Searching...' : 'Search'}
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-8">
        {/* Search Results */}
        {searchResults.length > 0 && (
          <div className="mb-8">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-general font-semibold text-foreground">
                Search Results ({searchResults.length})
              </h2>
              <button
                onClick={() => {
                  setSearchQuery('');
                  setSearchResults([]);
                }}
                className="text-foreground/70 hover:text-foreground text-sm"
              >
                Clear
              </button>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {searchResults.map((asset) => (
                <div
                  key={asset.id}
                  className="liquid-glass rounded-lg p-4 cursor-pointer hover:bg-background/70 transition-colors"
                  onClick={() => router.push(`/assets/${asset.id}`)}
                >
                  <div className="flex items-start justify-between mb-2">
                    <h3 className="font-semibold text-foreground">{asset.name}</h3>
                    <span className={`px-2 py-1 rounded-full text-xs font-semibold ${getRiskBadgeClass(asset.risk_level)}`}>
                      {asset.risk_level.toUpperCase()}
                    </span>
                  </div>
                  <p className="text-sm text-foreground/60 mb-1">{asset.category}</p>
                  <p className="text-xs text-foreground/50">{asset.location}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        <h1 className="text-3xl font-general font-semibold text-foreground mb-8">
          Fleet Dashboard
        </h1>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <StatCard
            label="Total Assets"
            value={stats?.total_assets || 0}
            subtitle={`${stats?.active_assets || 0} active`}
          />
          <StatCard
            label="High Risk Assets"
            value={stats?.high_risk_assets || 0}
            subtitle="Require attention"
            highlight="risk-high"
          />
          <StatCard
            label="Upcoming Maintenance"
            value={stats?.upcoming_maintenance || 0}
            subtitle="Next 7 days"
          />
          <StatCard
            label="Avg Condition Score"
            value={Math.round(stats?.average_condition_score || 0)}
            subtitle="Out of 100"
          />
        </div>

        {/* Health Overview */}
        {healthOverview && (
          <div className="liquid-glass rounded-lg p-6 mb-8">
            <h2 className="text-xl font-general font-semibold text-foreground mb-4">
              Fleet Health Overview
            </h2>
            <div className="grid grid-cols-3 gap-4">
              <div className="text-center">
                <div className="text-3xl font-bold text-green-400 mb-1">
                  {healthOverview.low_risk}
                </div>
                <div className="text-sm text-foreground/70">Low Risk</div>
              </div>
              <div className="text-center">
                <div className="text-3xl font-bold text-amber-400 mb-1">
                  {healthOverview.medium_risk}
                </div>
                <div className="text-sm text-foreground/70">Medium Risk</div>
              </div>
              <div className="text-center">
                <div className="text-3xl font-bold text-red-400 mb-1">
                  {healthOverview.high_risk}
                </div>
                <div className="text-sm text-foreground/70">High Risk</div>
              </div>
            </div>
          </div>
        )}

        {/* High Risk Assets */}
        {highRiskAssets.length > 0 && (
          <div className="liquid-glass rounded-lg p-6">
            <h2 className="text-xl font-general font-semibold text-foreground mb-4">
              High Risk Assets
            </h2>
            <div className="space-y-3">
              {highRiskAssets.map((asset) => (
                <div
                  key={asset.id}
                  className="flex items-center justify-between p-4 rounded-lg bg-background/50 hover:bg-background/70 transition-colors cursor-pointer"
                  onClick={() => router.push(`/assets/${asset.id}`)}
                >
                  <div className="flex-1">
                    <div className="font-semibold text-foreground">{asset.name}</div>
                    <div className="text-sm text-foreground/60">
                      {asset.category} • {asset.serial_number}
                    </div>
                  </div>
                  <div className="flex items-center gap-4">
                    <div className="text-right">
                      <div className="text-sm text-foreground/70">Condition</div>
                      <div className="font-mono text-red-400">
                        {Math.round(asset.condition_score)}%
                      </div>
                    </div>
                    <span className={`px-3 py-1 rounded-full text-xs font-semibold ${getRiskBadgeClass(asset.risk_level)}`}>
                      {asset.risk_level.toUpperCase()}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

function StatCard({ 
  label, 
  value, 
  subtitle, 
  highlight 
}: { 
  label: string; 
  value: number | string; 
  subtitle: string; 
  highlight?: string;
}) {
  return (
    <div className={`liquid-glass rounded-lg p-6 ${highlight ? highlight : ''}`}>
      <div className="text-sm text-foreground/70 mb-2">{label}</div>
      <div className="text-3xl font-bold text-foreground mb-1">{value}</div>
      <div className="text-xs text-foreground/60">{subtitle}</div>
    </div>
  );
}

