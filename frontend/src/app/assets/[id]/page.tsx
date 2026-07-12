'use client';

import { useEffect, useState } from 'react';
import { useRouter, useParams } from 'next/navigation';
import { useAuthStore } from '@/lib/store';
import { assetsApi } from '@/lib/api';
import type { Asset, MaintenanceRecord, UsageLog } from '@/lib/types';
import { getRiskBadgeClass, formatDate } from '@/lib/utils';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';

export default function AssetDetailPage() {
  const router = useRouter();
  const params = useParams();
  const assetId = parseInt(params.id as string);
  const { isAuthenticated } = useAuthStore();
  
  const [asset, setAsset] = useState<Asset | null>(null);
  const [maintenanceHistory, setMaintenanceHistory] = useState<MaintenanceRecord[]>([]);
  const [usageLogs, setUsageLogs] = useState<UsageLog[]>([]);
  const [riskAnalysis, setRiskAnalysis] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push('/login');
      return;
    }

    loadAssetData();
  }, [assetId]);

  const loadAssetData = async () => {
    try {
      const [assetData, maintenanceData, usageData] = await Promise.all([
        assetsApi.get(assetId),
        assetsApi.getMaintenanceHistory(assetId),
        assetsApi.getUsageLogs(assetId, { limit: 90 })
      ]);

      setAsset(assetData);
      setMaintenanceHistory(maintenanceData);
      setUsageLogs(usageData);

      // Fetch predictive analysis
      try {
        const response = await fetch(`http://localhost:8000/api/predictive/analyze/${assetId}`, {
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('token')}`
          }
        });
        if (response.ok) {
          const analysisData = await response.json();
          setRiskAnalysis(analysisData);
        }
      } catch (error) {
        console.error('Failed to load risk analysis:', error);
      }
    } catch (error) {
      console.error('Failed to load asset:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="text-foreground">Loading asset...</div>
      </div>
    );
  }

  if (!asset) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="text-foreground">Asset not found</div>
      </div>
    );
  }

  // Prepare chart data
  const chartData = usageLogs
    .slice()
    .reverse()
    .map(log => ({
      date: new Date(log.timestamp).toLocaleDateString(),
      temperature: log.temperature_celsius,
      vibration: log.vibration_level,
      runtime: log.runtime_hours
    }));

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b border-border">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <button
            onClick={() => router.push('/dashboard')}
            className="text-foreground/70 hover:text-foreground transition-colors"
          >
            ← Back to Dashboard
          </button>
          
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
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-8">
        {/* Asset Header */}
        <div className="flex items-start justify-between mb-8">
          <div>
            <h1 className="text-3xl font-general font-semibold text-foreground mb-2">
              {asset.name}
            </h1>
            <div className="flex items-center gap-4 text-foreground/70">
              <span>{asset.category}</span>
              <span>•</span>
              <span className="font-mono">{asset.serial_number}</span>
              <span>•</span>
              <span>{asset.location}</span>
            </div>
          </div>
          
          <span className={`px-4 py-2 rounded-full text-sm font-semibold ${getRiskBadgeClass(asset.risk_level)}`}>
            {asset.risk_level.toUpperCase()} RISK
          </span>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="liquid-glass rounded-lg p-6">
            <div className="text-sm text-foreground/70 mb-2">Condition Score</div>
            <div className="flex items-center gap-3">
              <div className="relative w-16 h-16">
                <svg className="transform -rotate-90" viewBox="0 0 36 36">
                  <path
                    d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                    fill="none"
                    stroke="rgba(255,255,255,0.1)"
                    strokeWidth="3"
                  />
                  <path
                    d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                    fill="none"
                    stroke={asset.condition_score > 70 ? '#4ade80' : asset.condition_score > 40 ? '#fbbf24' : '#ef4444'}
                    strokeWidth="3"
                    strokeDasharray={`${asset.condition_score}, 100`}
                  />
                </svg>
                <div className="absolute inset-0 flex items-center justify-center text-xs font-bold text-foreground">
                  {Math.round(asset.condition_score)}
                </div>
              </div>
              <div className="text-2xl font-bold text-foreground">
                {Math.round(asset.condition_score)}%
              </div>
            </div>
          </div>

          <div className="liquid-glass rounded-lg p-6">
            <div className="text-sm text-foreground/70 mb-2">Status</div>
            <div className="text-xl font-semibold text-foreground capitalize">
              {asset.status.replace('_', ' ')}
            </div>
          </div>

          <div className="liquid-glass rounded-lg p-6">
            <div className="text-sm text-foreground/70 mb-2">Current Value</div>
            <div className="text-xl font-semibold text-foreground">
              ${asset.current_value.toLocaleString()}
            </div>
          </div>

          <div className="liquid-glass rounded-lg p-6">
            <div className="text-sm text-foreground/70 mb-2">Warranty</div>
            <div className="text-xl font-semibold text-foreground">
              {asset.warranty_expiry_date 
                ? new Date(asset.warranty_expiry_date) > new Date()
                  ? 'Active'
                  : 'Expired'
                : 'N/A'
              }
            </div>
          </div>
        </div>

        {/* Risk Analysis */}
        {riskAnalysis && (
          <div className="liquid-glass rounded-lg p-6 mb-8">
            <h2 className="text-xl font-general font-semibold text-foreground mb-4">
              Risk Analysis
            </h2>
            
            {riskAnalysis.predicted_failure_date && (
              <div className="mb-4 p-4 rounded-lg bg-red-500/10 border border-red-500/20">
                <div className="text-sm text-foreground/70 mb-1">Predicted Failure Window</div>
                <div className="text-lg font-semibold text-red-400">
                  {formatDate(riskAnalysis.predicted_failure_date)}
                </div>
              </div>
            )}

            <div className="space-y-3">
              <h3 className="text-sm font-semibold text-foreground/70 uppercase tracking-wide">
                Contributing Factors
              </h3>
              
              {riskAnalysis.explanation.temperature_anomaly && (
                <div className="flex items-center justify-between p-3 rounded-lg bg-background/50">
                  <div>
                    <div className="text-foreground font-medium">Temperature Anomaly</div>
                    <div className="text-sm text-foreground/60">
                      {riskAnalysis.explanation.temperature_anomaly.consecutive_breaches} consecutive breaches detected
                    </div>
                  </div>
                  <div className="text-amber-400 font-mono text-sm">
                    z-score: {riskAnalysis.explanation.temperature_anomaly.z_score.toFixed(2)}
                  </div>
                </div>
              )}

              {riskAnalysis.explanation.vibration_elevated && (
                <div className="flex items-center justify-between p-3 rounded-lg bg-background/50">
                  <div>
                    <div className="text-foreground font-medium">Elevated Vibration</div>
                    <div className="text-sm text-foreground/60">
                      Vibration levels above normal threshold
                    </div>
                  </div>
                  <div className="text-amber-400 font-mono text-sm">
                    z-score: {riskAnalysis.explanation.vibration_elevated.z_score.toFixed(2)}
                  </div>
                </div>
              )}

              {riskAnalysis.explanation.maintenance_gap && (
                <div className="flex items-center justify-between p-3 rounded-lg bg-background/50">
                  <div>
                    <div className="text-foreground font-medium">Maintenance Overdue</div>
                    <div className="text-sm text-foreground/60">
                      {riskAnalysis.explanation.maintenance_gap.days_since_last} days since last service
                    </div>
                  </div>
                  <div className="text-red-400 font-semibold text-sm">
                    {riskAnalysis.explanation.maintenance_gap.severity}
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* QR Code */}
        {asset.qr_code_path && (
          <div className="liquid-glass rounded-lg p-6 mb-8">
            <h2 className="text-xl font-general font-semibold text-foreground mb-4">
              Asset QR Code
            </h2>
            <div className="flex items-center gap-6">
              <img 
                src={`http://localhost:8000${asset.qr_code_path}`}
                alt="Asset QR Code"
                className="w-32 h-32 bg-white p-2 rounded-lg"
              />
              <div>
                <p className="text-foreground/70 mb-2">
                  Scan this QR code with your mobile device for quick asset check-in/check-out
                </p>
                <a
                  href={`http://localhost:8000${asset.qr_code_path}`}
                  download={`asset-${asset.id}-qr.png`}
                  className="inline-block px-4 py-2 rounded-lg bg-foreground/10 hover:bg-foreground/20 text-foreground transition-colors"
                >
                  Download QR Code
                </a>
              </div>
            </div>
          </div>
        )}

        {/* Usage Telemetry Charts */}
        {chartData.length > 0 && (
          <div className="liquid-glass rounded-lg p-6 mb-8">
            <h2 className="text-xl font-general font-semibold text-foreground mb-6">
              Usage Telemetry (Last 90 Days)
            </h2>
            
            <div className="space-y-8">
              {/* Temperature Chart */}
              <div>
                <h3 className="text-sm font-semibold text-foreground/70 mb-3">Temperature (°C)</h3>
                <ResponsiveContainer width="100%" height={200}>
                  <LineChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                    <XAxis 
                      dataKey="date" 
                      stroke="rgba(255,255,255,0.5)"
                      tick={{ fill: 'rgba(255,255,255,0.7)' }}
                    />
                    <YAxis 
                      stroke="rgba(255,255,255,0.5)"
                      tick={{ fill: 'rgba(255,255,255,0.7)' }}
                    />
                    <Tooltip 
                      contentStyle={{ 
                        backgroundColor: 'rgba(0,0,0,0.8)', 
                        border: '1px solid rgba(255,255,255,0.2)',
                        borderRadius: '8px'
                      }}
                    />
                    <Line 
                      type="monotone" 
                      dataKey="temperature" 
                      stroke="#ef4444" 
                      strokeWidth={2}
                      dot={false}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>

              {/* Vibration Chart */}
              <div>
                <h3 className="text-sm font-semibold text-foreground/70 mb-3">Vibration Level</h3>
                <ResponsiveContainer width="100%" height={200}>
                  <LineChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                    <XAxis 
                      dataKey="date" 
                      stroke="rgba(255,255,255,0.5)"
                      tick={{ fill: 'rgba(255,255,255,0.7)' }}
                    />
                    <YAxis 
                      stroke="rgba(255,255,255,0.5)"
                      tick={{ fill: 'rgba(255,255,255,0.7)' }}
                    />
                    <Tooltip 
                      contentStyle={{ 
                        backgroundColor: 'rgba(0,0,0,0.8)', 
                        border: '1px solid rgba(255,255,255,0.2)',
                        borderRadius: '8px'
                      }}
                    />
                    <Line 
                      type="monotone" 
                      dataKey="vibration" 
                      stroke="#fbbf24" 
                      strokeWidth={2}
                      dot={false}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        )}

        {/* Maintenance History */}
        {maintenanceHistory.length > 0 && (
          <div className="liquid-glass rounded-lg p-6">
            <h2 className="text-xl font-general font-semibold text-foreground mb-4">
              Maintenance History
            </h2>
            <div className="space-y-3">
              {maintenanceHistory.map((record) => (
                <div 
                  key={record.id}
                  className="flex items-start justify-between p-4 rounded-lg bg-background/50"
                >
                  <div className="flex-1">
                    <div className="font-semibold text-foreground mb-1">
                      {record.maintenance_type.replace('_', ' ').toUpperCase()}
                    </div>
                    <div className="text-sm text-foreground/70 mb-2">
                      {record.description}
                    </div>
                    <div className="text-xs text-foreground/50">
                      Performed by: {record.performed_by || 'N/A'}
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-sm text-foreground/70 mb-1">
                      {formatDate(record.scheduled_date)}
                    </div>
                    <div className="text-xs text-foreground/50">
                      Cost: ${record.cost.toLocaleString()}
                    </div>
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

