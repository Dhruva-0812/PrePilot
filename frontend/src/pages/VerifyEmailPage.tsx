import React, { useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { CheckCircle2, Loader2, ShieldCheck } from "lucide-react";
import AuthSplitLayout from "../components/auth/AuthSplitLayout";
import { api, ApiError } from "../lib/api";
import { useAuth } from "../context/AuthContext";

export default function VerifyEmailPage() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const { refreshUser } = useAuth();
  const [token, setToken] = useState(params.get("token") || "");
  const nextPath = params.get("next") || "/onboarding";
  const [status, setStatus] = useState<"idle" | "verified" | "error">("idle");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  const handleVerify = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setMessage("");
    try {
      const res = await api.post<{ message: string }>("/api/auth/verify-email", { token });
      setStatus("verified");
      setMessage(res.message);
      await refreshUser();
    } catch (err) {
      setStatus("error");
      setMessage(err instanceof ApiError ? err.message : "Verification failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthSplitLayout
      title="Verify your email"
      subtitle="Confirm your email address before calibrating your personalized PrepPilot roadmap."
    >
      <form onSubmit={handleVerify} className="space-y-4">
        {status === "verified" && (
          <div className="flex items-center gap-2.5 rounded-xl border border-[#35D6C0]/40 bg-[#35D6C0]/10 p-4 text-sm text-[#35D6C0]">
            <CheckCircle2 className="h-5 w-5 shrink-0" />
            <span>{message}</span>
          </div>
        )}
        {status === "error" && (
          <div className="rounded-xl border border-red-500/40 bg-red-500/10 p-3 text-sm text-red-400">{message}</div>
        )}

        <div>
          <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">Verification Token</label>
          <input
            type="text"
            required
            value={token}
            onChange={(e) => setToken(e.target.value)}
            placeholder="Paste verification token"
            className="input-field font-mono text-xs"
          />
        </div>

        {status !== "verified" ? (
          <button type="submit" disabled={loading} className="btn-primary flex w-full items-center justify-center gap-2 py-3 text-sm">
            {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <ShieldCheck className="h-4 w-4" />}
            <span>Verify Email</span>
          </button>
        ) : (
          <button
            type="button"
            onClick={() => navigate(nextPath)}
            className="btn-primary w-full py-3 text-sm"
          >
            Continue to Onboarding
          </button>
        )}

        <button
          type="button"
          onClick={() => navigate(nextPath)}
          className="w-full rounded-xl border border-[var(--border-subtle)] py-2.5 text-xs font-medium text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
        >
          Skip for now &amp; verify later in Settings
        </button>
      </form>
    </AuthSplitLayout>
  );
}
