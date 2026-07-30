'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { Bot } from 'lucide-react';
import { createClient } from '@/lib/supabase';

import { setBusinessContext } from '@/store/slices/authSlice';
import { useAppDispatch } from '@/store/hook';

export default function LoginPage() {
  const router   = useRouter();
  const dispatch = useAppDispatch();

  const [email,    setEmail]    = useState('');
  const [password, setPassword] = useState('');
  const [error,    setError]    = useState('');
  const [loading,  setLoading]  = useState(false);

  async function handleLogin(e: React.FormEvent) {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const supabase = createClient();

      // 1. Sign in with Supabase
      const { data: authData, error: authError } =
        await supabase.auth.signInWithPassword({ email, password });

      if (authError || !authData.user) {
        setError(authError?.message || 'Login failed. Please check your credentials.');
        return;
      }

      // 2. Fetch business context for this user
      const { data: userRow, error: userError } = await supabase
        .from('users')
        .select('business_id, businesses(name)')
        .eq('id', authData.user.id)
        .single();

      if (userError || !userRow) {
        setError('No business account linked to this user.');
        return;
      }

      // 3. Store in Redux (handles both array and object returns from Supabase)
      const rawBiz = userRow.businesses as unknown;
      const bizName =
        (Array.isArray(rawBiz)
          ? (rawBiz[0] as { name?: string })?.name
          : (rawBiz as { name?: string })?.name) ?? 'My Business';

      dispatch(
        setBusinessContext({
          businessId:   userRow.business_id,
          businessName: bizName,
          currency:     'BDT',
          userEmail:    authData.user.email ?? '',
        })
      );

      // 4. Navigate to dashboard
      router.push('/dashboard');
    } catch {
      setError('An unexpected error occurred. Please try again.');
    } finally {
      setLoading(false);
    }
  }


  return (
    <div className="auth-page">
      <div className="auth-card">
        {/* Logo */}
        <div className="auth-logo">
          <div className="auth-logo-icon">
            <Bot size={20} />
          </div>
          <span className="auth-logo-text">BizPilot AI</span>
        </div>

        <h1 className="auth-title">Welcome back</h1>
        <p className="auth-subtitle">Sign in to your business dashboard</p>

        {error && <div className="alert-error">{error}</div>}

        <form onSubmit={handleLogin}>
          <div className="form-group">
            <label htmlFor="email" className="form-label">Email address</label>
            <input
              id="email"
              type="email"
              className="form-input"
              placeholder="owner@mybusiness.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              autoComplete="email"
            />
          </div>

          <div className="form-group">
            <label htmlFor="password" className="form-label">Password</label>
            <input
              id="password"
              type="password"
              className="form-input"
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              autoComplete="current-password"
            />
          </div>

          <button
            id="btn-login"
            type="submit"
            className="btn-primary"
            disabled={loading}
            style={{ marginTop: 8 }}
          >
            {loading ? (
              <>
                <span className="spinner" />
                Signing in...
              </>
            ) : (
              'Sign in'
            )}
          </button>
        </form>
      </div>
    </div>
  );
}
