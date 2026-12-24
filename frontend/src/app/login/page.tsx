// Copyright (c) 2026 Ankan Ghosh
// All rights reserved.

'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '@/lib/store';
import { authApi } from '@/lib/api';

export default function LoginPage() {
  const router = useRouter();
  const { setAuth } = useAuthStore();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const response = await authApi.login(email, password);
      setAuth(response.user, response.access_token);
      router.push('/dashboard');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  // Quick login buttons for demo
  const quickLogin = async (role: string) => {
    const credentials: Record<string, { email: string; password: string }> = {
      admin: { email: 'admin@yantraiq.com', password: 'admin123' },
      manager: { email: 'manager@yantraiq.com', password: 'manager123' },
      technician: { email: 'tech@yantraiq.com', password: 'tech123' },
      employee: { email: 'employee@yantraiq.com', password: 'employee123' }
    };

    const creds = credentials[role];
    setEmail(creds.email);
    setPassword(creds.password);
    
    setError('');
    setLoading(true);

    try {
      const response = await authApi.login(creds.email, creds.password);
      setAuth(response.user, response.access_token);
      router.push('/dashboard');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-background flex items-center justify-center px-6">
      <div className="w-full max-w-md">
        {/* Logo */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-2 mb-2">
            <span className="font-devanagari font-semibold text-3xl text-foreground">यंत्र</span>
            <span
              className="font-general font-semibold text-3xl bg-clip-text text-transparent"
              style={{
                backgroundImage: 'linear-gradient(to left, #6366f1, #a855f7, #fcd34d)',
              }}
            >
              IQ
            </span>
          </div>
          <p className="text-foreground/70 text-sm">Enterprise Asset & Resource Management</p>
        </div>

        {/* Login Form */}
        <div className="liquid-glass rounded-lg p-8">
          <h2 className="text-2xl font-general font-semibold text-foreground mb-6">
            Sign In
          </h2>

          {error && (
            <div className="mb-4 p-3 rounded-lg bg-red-500/10 border border-red-500/20 text-red-400 text-sm">
              {error}
            </div>
          )}

          <form onSubmit={handleLogin} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-foreground/70 mb-2">
                Email
              </label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full px-4 py-2 rounded-lg bg-background/50 border border-foreground/10 text-foreground focus:outline-none focus:border-foreground/30 transition-colors"
                placeholder="your@email.com"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-foreground/70 mb-2">
                Password
              </label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full px-4 py-2 rounded-lg bg-background/50 border border-foreground/10 text-foreground focus:outline-none focus:border-foreground/30 transition-colors"
                placeholder="••••••••"
                required
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 rounded-lg bg-gradient-to-r from-indigo-500 via-purple-500 to-amber-400 text-white font-semibold hover:opacity-90 transition-opacity disabled:opacity-50"
            >
              {loading ? 'Signing in...' : 'Sign In'}
            </button>
          </form>

          {/* Quick Login for Demo */}
          <div className="mt-6 pt-6 border-t border-foreground/10">
            <p className="text-xs text-foreground/50 mb-3 text-center">Quick Demo Login</p>
            <div className="grid grid-cols-2 gap-2">
              <button
                onClick={() => quickLogin('admin')}
                disabled={loading}
                className="px-3 py-2 rounded-lg bg-background/50 hover:bg-background/70 text-foreground/70 text-sm transition-colors disabled:opacity-50"
              >
                Admin
              </button>
              <button
                onClick={() => quickLogin('manager')}
                disabled={loading}
                className="px-3 py-2 rounded-lg bg-background/50 hover:bg-background/70 text-foreground/70 text-sm transition-colors disabled:opacity-50"
              >
                Manager
              </button>
              <button
                onClick={() => quickLogin('technician')}
                disabled={loading}
                className="px-3 py-2 rounded-lg bg-background/50 hover:bg-background/70 text-foreground/70 text-sm transition-colors disabled:opacity-50"
              >
                Technician
              </button>
              <button
                onClick={() => quickLogin('employee')}
                disabled={loading}
                className="px-3 py-2 rounded-lg bg-background/50 hover:bg-background/70 text-foreground/70 text-sm transition-colors disabled:opacity-50"
              >
                Employee
              </button>
            </div>
          </div>
        </div>

        {/* Back to Home */}
        <div className="text-center mt-6">
          <button
            onClick={() => router.push('/')}
            className="text-foreground/70 hover:text-foreground text-sm transition-colors"
          >
            ← Back to Home
          </button>
        </div>
      </div>
    </div>
  );
}

