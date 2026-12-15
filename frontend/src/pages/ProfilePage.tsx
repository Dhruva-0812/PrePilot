import React, { useState } from "react";
import { CheckCircle2, Save, User as UserIcon } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { api } from "../lib/api";

export default function ProfilePage() {
  const { user, refreshUser } = useAuth();
  const [fullName, setFullName] = useState(user?.full_name || "");
  const [educationLevel, setEducationLevel] = useState(user?.education_level || "");
  const [currentPhase, setCurrentPhase] = useState(user?.current_phase || "");
  const [avatarUrl, setAvatarUrl] = useState(user?.avatar_url || "");
  const [languages, setLanguages] = useState((user?.preferred_languages || []).join(", "));
  const [goals, setGoals] = useState((user?.learning_goals || []).join(", "));
  const [saved, setSaved] = useState(false);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.patch("/api/profile/me", {
      full_name: fullName,
      education_level: educationLevel,
      current_phase: currentPhase,
      avatar_url: avatarUrl,
      preferred_languages: languages.split(",").map((s) => s.trim()).filter(Boolean),
      learning_goals: goals.split(",").map((s) => s.trim()).filter(Boolean),
    });
    await refreshUser();
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold sm:text-3xl">Learner Profile</h1>
        <p className="mt-1 text-sm text-[var(--text-secondary)]">Update your academic profile, avatar, and focus phase.</p>
      </div>

      <form onSubmit={handleSave} className="aurora-card space-y-5 p-6">
        <div className="flex items-center gap-4">
          {avatarUrl ? (
            <img src={avatarUrl} alt="Avatar" className="h-16 w-16 rounded-2xl object-cover" />
          ) : (
            <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-[#7865F5] to-[#35D6C0] text-white">
              <UserIcon className="h-8 w-8" />
            </div>
          )}
          <div className="flex-1">
            <div className="font-display text-lg font-bold">{user?.full_name}</div>
            <div className="text-xs text-[var(--text-secondary)]">
              {user?.email} · {user?.email_verified ? "Verified" : "Unverified"} · {user?.streak_days}d streak
            </div>
          </div>
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">Full Name</label>
            <input value={fullName} onChange={(e) => setFullName(e.target.value)} className="input-field text-sm" />
          </div>
          <div>
            <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">Education Level</label>
            <input value={educationLevel} onChange={(e) => setEducationLevel(e.target.value)} className="input-field text-sm" />
          </div>
          <div>
            <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">Current Learning Phase</label>
            <input value={currentPhase} onChange={(e) => setCurrentPhase(e.target.value)} className="input-field text-sm" />
          </div>
          <div>
            <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">Profile Image URL</label>
            <input
              type="url"
              value={avatarUrl}
              onChange={(e) => setAvatarUrl(e.target.value)}
              placeholder="https://..."
              className="input-field text-sm"
            />
          </div>
        </div>

        <div>
          <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">
            Preferred Languages (comma-separated)
          </label>
          <input value={languages} onChange={(e) => setLanguages(e.target.value)} className="input-field font-mono text-xs" />
        </div>

        <div>
          <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">
            Learning Goals (comma-separated)
          </label>
          <input value={goals} onChange={(e) => setGoals(e.target.value)} className="input-field text-xs" />
        </div>

        <div className="flex items-center gap-3">
          <button type="submit" className="btn-primary inline-flex items-center gap-2 px-5 py-2.5 text-sm">
            <Save className="h-4 w-4" /> Save Profile
          </button>
          {saved && (
            <span className="inline-flex items-center gap-1 text-xs text-[#35D6C0]">
              <CheckCircle2 className="h-4 w-4" /> Saved
            </span>
          )}
        </div>
      </form>
    </div>
  );
}
