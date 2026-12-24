// Copyright (c) 2026 Ankan Ghosh
// All rights reserved.

'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '@/lib/store';
import { formatRelativeTime } from '@/lib/utils';

interface Notification {
  id: string;
  type: 'risk_alert' | 'maintenance_alert' | 'asset_update' | 'info';
  title: string;
  message: string;
  timestamp: string;
  asset_id?: number;
  asset_name?: string;
  risk_level?: string;
  read: boolean;
}

export default function NotificationsPage() {
  const router = useRouter();
  const { user, isAuthenticated } = useAuthStore();
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [ws, setWs] = useState<WebSocket | null>(null);

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push('/login');
      return;
    }

    // Connect to WebSocket
    const websocket = new WebSocket('ws://localhost:8000/ws');
    
    websocket.onopen = () => {
      console.log('WebSocket connected');
    };

    websocket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      
      // Create notification from WebSocket message
      if (data.type === 'risk_alert') {
        addNotification({
          id: `${data.type}-${Date.now()}`,
          type: 'risk_alert',
          title: 'High Risk Alert',
          message: data.details.message,
          timestamp: data.timestamp,
          asset_id: data.asset_id,
          asset_name: data.details.asset_name,
          risk_level: data.risk_level,
          read: false
        });
      } else if (data.type === 'maintenance_alert') {
        addNotification({
          id: `${data.type}-${Date.now()}`,
          type: 'maintenance_alert',
          title: 'Maintenance Alert',
          message: data.details.message || 'Maintenance scheduled',
          timestamp: data.timestamp,
          asset_id: data.asset_id,
          read: false
        });
      } else if (data.type === 'asset_update') {
        // Only show critical updates
        if (data.data.risk_level === 'high') {
          addNotification({
            id: `${data.type}-${Date.now()}`,
            type: 'asset_update',
            title: 'Asset Status Update',
            message: `${data.data.asset_name} condition changed`,
            timestamp: data.timestamp,
            asset_id: data.asset_id,
            read: false
          });
        }
      }
    };

    websocket.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    websocket.onclose = () => {
      console.log('WebSocket disconnected');
    };

    setWs(websocket);

    return () => {
      websocket.close();
    };
  }, []);

  const addNotification = (notification: Notification) => {
    setNotifications(prev => [notification, ...prev].slice(0, 50)); // Keep last 50
  };

  const markAsRead = (id: string) => {
    setNotifications(prev =>
      prev.map(n => n.id === id ? { ...n, read: true } : n)
    );
  };

  const markAllAsRead = () => {
    setNotifications(prev => prev.map(n => ({ ...n, read: true })));
  };

  const clearAll = () => {
    setNotifications([]);
  };

  const getNotificationIcon = (type: string) => {
    switch (type) {
      case 'risk_alert':
        return '⚠️';
      case 'maintenance_alert':
        return '🔧';
      case 'asset_update':
        return '📊';
      default:
        return 'ℹ️';
    }
  };

  const getNotificationColor = (type: string) => {
    switch (type) {
      case 'risk_alert':
        return 'border-red-500/20 bg-red-500/5';
      case 'maintenance_alert':
        return 'border-amber-500/20 bg-amber-500/5';
      case 'asset_update':
        return 'border-blue-500/20 bg-blue-500/5';
      default:
        return 'border-foreground/10 bg-background/50';
    }
  };

  const unreadCount = notifications.filter(n => !n.read).length;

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
      <main className="max-w-4xl mx-auto px-6 py-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-general font-semibold text-foreground mb-2">
              Notifications
            </h1>
            {unreadCount > 0 && (
              <p className="text-foreground/70">
                {unreadCount} unread notification{unreadCount !== 1 ? 's' : ''}
              </p>
            )}
          </div>

          <div className="flex gap-3">
            {notifications.length > 0 && (
              <>
                <button
                  onClick={markAllAsRead}
                  className="px-4 py-2 rounded-lg bg-foreground/10 hover:bg-foreground/20 text-foreground text-sm transition-colors"
                >
                  Mark all read
                </button>
                <button
                  onClick={clearAll}
                  className="px-4 py-2 rounded-lg bg-foreground/10 hover:bg-foreground/20 text-foreground text-sm transition-colors"
                >
                  Clear all
                </button>
              </>
            )}
          </div>
        </div>

        {/* WebSocket Status */}
        <div className="mb-6 flex items-center gap-2 text-sm">
          <div className={`w-2 h-2 rounded-full ${ws?.readyState === WebSocket.OPEN ? 'bg-green-400 pulse-subtle' : 'bg-gray-400'}`} />
          <span className="text-foreground/70">
            {ws?.readyState === WebSocket.OPEN ? 'Live updates active' : 'Connecting...'}
          </span>
        </div>

        {/* Notifications List */}
        {notifications.length === 0 ? (
          <div className="liquid-glass rounded-lg p-12 text-center">
            <div className="text-4xl mb-4">🔔</div>
            <p className="text-foreground/70">No notifications yet</p>
            <p className="text-foreground/50 text-sm mt-2">
              You'll see real-time alerts here when assets need attention
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            {notifications.map((notification) => (
              <div
                key={notification.id}
                className={`liquid-glass rounded-lg p-4 cursor-pointer transition-all ${
                  getNotificationColor(notification.type)
                } ${!notification.read ? 'border-l-4' : ''}`}
                onClick={() => {
                  markAsRead(notification.id);
                  if (notification.asset_id) {
                    router.push(`/assets/${notification.asset_id}`);
                  }
                }}
              >
                <div className="flex items-start gap-4">
                  <div className="text-2xl">{getNotificationIcon(notification.type)}</div>
                  
                  <div className="flex-1">
                    <div className="flex items-start justify-between mb-1">
                      <h3 className="font-semibold text-foreground">
                        {notification.title}
                      </h3>
                      {!notification.read && (
                        <span className="w-2 h-2 rounded-full bg-blue-400" />
                      )}
                    </div>
                    
                    <p className="text-foreground/70 text-sm mb-2">
                      {notification.message}
                    </p>
                    
                    {notification.asset_name && (
                      <p className="text-foreground/50 text-xs mb-2">
                        Asset: {notification.asset_name}
                      </p>
                    )}
                    
                    <p className="text-foreground/50 text-xs">
                      {formatRelativeTime(notification.timestamp)}
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}

