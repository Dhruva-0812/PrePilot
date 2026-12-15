import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Eye, EyeOff, Loader2, UserPlus } from "lucide-react";
import AuthSplitLayout from "../components/auth/AuthSplitLayout";
import { api, ApiError } from "../lib/api";
import { useAuth } from "../context/AuthContext";
import type { User } from "../types";

const GOALS = ["GATE CS 2027", "Software Placements", "DSA Mastery", "AI/ML Engineering", "B.E. Honours"];
const LANGUAGES = ["Python", "C", "C++", "Java", "TypeScript"];

export default function RegisterPage() {
  const navigate = useNavigate();
  const { loginWithToken } = useAuth();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPwd, setShowPwd] = useState(false);
  const [educationLevel, setEducationLevel] = useState("B.E. / B.Tech CSE");
  const [learningGoals, setLearningGoals] = useState<string[]>(["GATE CS 2027", "Software Placements"]);
  const [preferredLanguages, setPreferredLanguages] = useState<string[]>(["Python", "C"]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const toggleItem = (list: string[], setList: (v: string[]) => void, item: string) => {
    setList(list.includes(item) ? list.filter((x) => x !== item) : [...list, item]);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    if (password.length < 8) {
      setError("Password must be at least 8 characters long.");
      return;
    }
    setLoading(true);
    try {
      const res = await api.post<{
        access_token: string;
        user: User;
        dev_verification_token?: string;
      }>("/api/auth/register", {
        full_name: fullName,
        email,
        password,
        education_level: educationLevel,
        learning_goals: learningGoals.length ? learningGoals : ["DSA Mastery"],
        preferred_languages: preferredLanguages.length ? preferredLanguages : ["Python", "C"],
      });
      loginWithToken(res.access_token, res.user, true);
      if (res.dev_verification_token) {
        navigate(`/verify-email?token=${encodeURIComponent(res.dev_verification_token)}&next=/onboarding`);
      } else {
        navigate("/onboarding");
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Registration failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthSplitLayout
      title="Create your PrepPilot account"
      subtitle="Personalize your curriculum for programming, GATE 2027, placements, and AI projects."
    >
      <form onSubmit={handleSubmit} className="space-y-4">
        {error && (
          <div className="rounded-xl border border-red-500/40 bg-red-500/10 px-4 py-3 text-sm text-red-400">
            {error}
          </div>
        )}

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">Full Name</label>
            <input
              type="text"
              required
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              placeholder="Dhruva Sharma"
              className="input-field text-sm"
            />
          </div>
          <div>
            <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">Education Level</label>
            <select
              value={educationLevel}
              onChange={(e) => setEducationLevel(e.target.value)}
              className="input-field text-sm"
            >
              <option>B.E. / B.Tech CSE</option>
              <option>B.E. CSE (Honours AI/ML)</option>
              <option>M.Tech / MCA</option>
              <option>B.Sc Computer Science</option>
              <option>Working Engineer</option>
            </select>
          </div>
        </div>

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
          <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">Password (min 8 chars)</label>
          <div className="relative">
            <input
              type={showPwd ? "text" : "password"}
              required
              minLength={8}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Create a strong password"
              className="input-field pr-10 text-sm"
            />
            <button
              type="button"
              onClick={() => setShowPwd((v) => !v)}
              className="absolute right-3 top-1/2 -translate-y-1/2 text-[var(--text-secondary)]"
            >
              {showPwd ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
            </button>
          </div>
        </div>

        <div>
          <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">Learning Goals</label>
          <div className="flex flex-wrap gap-2">
            {GOALS.map((g) => {
              const active = learningGoals.includes(g);
              return (
                <button
                  type="button"
                  key={g}
                  onClick={() => toggleItem(learningGoals, setLearningGoals, g)}
                  className={`rounded-lg border px-2.5 py-1 text-xs font-medium transition ${
                    active
                      ? "border-[#7865F5] bg-[#7865F5]/20 text-[#7865F5] dark:text-white"
                      : "border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-secondary)]"
                  }`}
                >
                  {g}
                </button>
              );
            })}
          </div>
        </div>

        <div>
          <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">
            Preferred Programming Languages
          </label>
          <div className="flex flex-wrap gap-2">
            {LANGUAGES.map((l) => {
              const active = preferredLanguages.includes(l);
              return (
                <button
                  type="button"
                  key={l}
                  onClick={() => toggleItem(preferredLanguages, setPreferredLanguages, l)}
                  className={`rounded-lg border px-2.5 py-1 font-mono text-xs font-medium transition ${
                    active
                      ? "border-[#35D6C0] bg-[#35D6C0]/20 text-[#35D6C0]"
                      : "border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-secondary)]"
                  }`}
                >
                  {l}
                </button>
              );
            })}
          </div>
        </div>

        <button type="submit" disabled={loading} className="btn-primary flex w-full items-center justify-center gap-2 py-3 text-sm">
          {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <UserPlus className="h-4 w-4" />}
          <span>{loading ? "Creating account..." : "Create Account & Continue"}</span>
        </button>

        <p className="pt-1 text-center text-sm text-[var(--text-secondary)]">
          Already have an account?{" "}
          <Link to="/login" className="font-semibold text-[#7865F5] hover:underline">
            Sign in
          </Link>
        </p>
      </form>
    </AuthSplitLayout>
  );
}
