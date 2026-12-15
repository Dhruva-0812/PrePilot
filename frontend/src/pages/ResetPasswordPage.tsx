import React, { useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { KeyRound, Loader2 } from "lucide-react";
import AuthSplitLayout from "../components/auth/AuthSplitLayout";
import { api, ApiError } from "../lib/api";

export default function ResetPasswordPage() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const [token, setToken] = useState(params.get("token") || "");
  const [newPassword, setNewPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const res = await api.post<{ message: string }>("/api/auth/reset-password", {
        token,
        new_password: newPassword,
      });
      setSuccess(res.message);
      setTimeout(() => navigate("/login"), 1200);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unable to reset password.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthSplitLayout title="Choose a new password" subtitle="Paste your reset token and set a new strong password.">
      <form onSubmit={handleSubmit} className="space-y-4">
        {error && <div className="rounded-xl border border-red-500/40 bg-red-500/10 p-3 text-sm text-red-400">{error}</div>}
        {success && <div className="rounded-xl border border-[#35D6C0]/40 bg-[#35D6C0]/10 p-3 text-sm text-[#35D6C0]">{success}</div>}

        <div>
          <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">Reset Token</label>
          <input
            type="text"
            required
            value={token}
            onChange={(e) => setToken(e.target.value)}
            placeholder="Paste reset token"
            className="input-field font-mono text-xs"
          />
        </div>

        <div>
          <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">New Password (min 8 chars)</label>
          <input
            type="password"
            required
            minLength={8}
            value={newPassword}
            onChange={(e) => setNewPassword(e.target.value)}
            placeholder="Enter new password"
            className="input-field text-sm"
          />
        </div>

        <button type="submit" disabled={loading} className="btn-primary flex w-full items-center justify-center gap-2 py-3 text-sm">
          {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <KeyRound className="h-4 w-4" />}
          <span>Reset Password</span>
        </button>

        <p className="text-center text-sm text-[var(--text-secondary)]">
          <Link to="/login" className="text-[#7865F5] hover:underline">
            Return to Login
          </Link>
        </p>
      </form>
    </AuthSplitLayout>
  );
}
