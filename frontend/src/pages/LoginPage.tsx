import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Eye, EyeOff, Loader2, LogIn } from "lucide-react";
import AuthSplitLayout from "../components/auth/AuthSplitLayout";
import { api, ApiError } from "../lib/api";
import { useAuth } from "../context/AuthContext";
import type { User } from "../types";

export default function LoginPage() {
  const navigate = useNavigate();
  const { loginWithToken } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPwd, setShowPwd] = useState(false);
  const [rememberMe, setRememberMe] = useState(true);
  const [googleEnabled, setGoogleEnabled] = useState(false);
  const [error, setError] = useState("");
  const [info, setInfo] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api
      .get<{ google_enabled: boolean }>("/api/auth/config")
      .then((res) => setGoogleEnabled(res.google_enabled))
      .catch(() => {});
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setInfo("");
    setLoading(true);
    try {
      const res = await api.post<{ access_token: string; user: User }>("/api/auth/login", {
        email,
        password,
        remember_me: rememberMe,
      });
      loginWithToken(res.access_token, res.user, rememberMe);
      if (res.user.preferences?.onboarding_completed) {
        navigate("/app/dashboard");
      } else {
        navigate("/onboarding");
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unable to sign in.");
    } finally {
      setLoading(false);
    }
  };

  const handleGoogle = () => {
    if (!googleEnabled) {
      setInfo("Google Sign-In is not configured on this server (GOOGLE_CLIENT_ID unset). Use email & password login.");
      return;
    }
    setInfo("Redirecting to Google OAuth...");
  };

  return (
    <AuthSplitLayout title="Welcome back" subtitle="Sign in to continue your daily learning mission.">
      <form onSubmit={handleSubmit} className="space-y-4">
        {error && (
          <div className="rounded-xl border border-red-500/40 bg-red-500/10 px-4 py-3 text-sm text-red-400">
            {error}
          </div>
        )}
        {info && (
          <div className="rounded-xl border border-[#FFB86B]/40 bg-[#FFB86B]/10 px-4 py-3 text-sm text-[#FFB86B]">
            {info}
          </div>
        )}

        <div>
          <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">Email address</label>
          <input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="you@university.edu"
            className="input-field text-sm"
          />
        </div>

        <div>
          <div className="mb-1.5 flex items-center justify-between">
            <label className="text-xs font-medium text-[var(--text-secondary)]">Password</label>
            <Link to="/forgot-password" className="text-xs font-medium text-[#7865F5] hover:underline">
              Forgot password?
            </Link>
          </div>
          <div className="relative">
            <input
              type={showPwd ? "text" : "password"}
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter your password"
              className="input-field pr-10 text-sm"
            />
            <button
              type="button"
              onClick={() => setShowPwd((v) => !v)}
              aria-label="Toggle password visibility"
              className="absolute right-3 top-1/2 -translate-y-1/2 text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
            >
              {showPwd ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
            </button>
          </div>
        </div>

        <label className="flex items-center gap-2 text-xs text-[var(--text-secondary)]">
          <input
            type="checkbox"
            checked={rememberMe}
            onChange={(e) => setRememberMe(e.target.checked)}
            className="h-4 w-4 rounded accent-[#7865F5]"
          />
          <span>Remember me for 14 days</span>
        </label>

        <button type="submit" disabled={loading} className="btn-primary flex w-full items-center justify-center gap-2 py-3 text-sm">
          {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <LogIn className="h-4 w-4" />}
          <span>{loading ? "Signing in..." : "Sign In"}</span>
        </button>

        <button
          type="button"
          onClick={handleGoogle}
          className="flex w-full items-center justify-center gap-2 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] py-2.5 text-sm font-medium hover:bg-[var(--bg-elevated)]"
        >
          <span className="font-mono text-xs font-bold text-[#35D6C0]">G</span>
          <span>Continue with Google {googleEnabled ? "" : "(Optional)"}</span>
        </button>

        <p className="pt-2 text-center text-sm text-[var(--text-secondary)]">
          New to PrepPilot?{" "}
          <Link to="/register" className="font-semibold text-[#7865F5] hover:underline">
            Create an account
          </Link>
        </p>
      </form>
    </AuthSplitLayout>
  );
}
