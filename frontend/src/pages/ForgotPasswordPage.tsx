import React, { useState } from "react";
import { Link } from "react-router-dom";
import { Loader2, Mail } from "lucide-react";
import AuthSplitLayout from "../components/auth/AuthSplitLayout";
import { api, ApiError } from "../lib/api";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [devToken, setDevToken] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setMessage("");
    try {
      const res = await api.post<{ message: string; dev_reset_token?: string }>("/api/auth/forgot-password", { email });
      setMessage(res.message);
      if (res.dev_reset_token) setDevToken(res.dev_reset_token);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to submit request.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthSplitLayout title="Reset your password" subtitle="Enter your account email and we'll issue a secure reset token.">
      <form onSubmit={handleSubmit} className="space-y-4">
        {error && <div className="rounded-xl border border-red-500/40 bg-red-500/10 p-3 text-sm text-red-400">{error}</div>}
        {message && (
          <div className="rounded-xl border border-[#35D6C0]/40 bg-[#35D6C0]/10 p-4 text-sm text-[#35D6C0]">
            <p>{message}</p>
            {devToken && (
              <div className="mt-3">
                <Link
                  to={`/reset-password?token=${encodeURIComponent(devToken)}`}
                  className="inline-block rounded-lg bg-[#7865F5] px-3 py-1.5 text-xs font-semibold text-white"
                >
                  Open Reset Password Page (Dev Token)
                </Link>
              </div>
            )}
          </div>
        )}

        <div>
          <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">Account Email</label>
          <input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="you@university.edu"
            className="input-field text-sm"
          />
        </div>

        <button type="submit" disabled={loading} className="btn-primary flex w-full items-center justify-center gap-2 py-3 text-sm">
          {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Mail className="h-4 w-4" />}
          <span>Send Reset Instructions</span>
        </button>

        <p className="text-center text-sm text-[var(--text-secondary)]">
          Remembered your password?{" "}
          <Link to="/login" className="font-semibold text-[#7865F5] hover:underline">
            Back to Login
          </Link>
        </p>
      </form>
    </AuthSplitLayout>
  );
}
