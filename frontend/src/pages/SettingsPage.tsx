import React, { useState } from "react";
import { CheckCircle2, Download, KeyRound, Save } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";
import { api, ApiError } from "../lib/api";

export default function SettingsPage() {
  const { user, refreshUser } = useAuth();
  const { theme, setTheme } = useTheme();
  const p = user?.preferences;

  const [dailyHours, setDailyHours] = useState(p?.daily_study_hours || 4);
  const [gateStatus, setGateStatus] = useState(p?.gate_status || "Preparing for GATE 2027 CS");
  const [placementGoals, setPlacementGoals] = useState(p?.placement_goals || "Product Engineering & AI/ML");
  const [notificationsEnabled, setNotificationsEnabled] = useState(p?.notifications_enabled ?? true);
  const [reminderTime, setReminderTime] = useState(p?.daily_reminder_time || "08:30");
  const [prefsSaved, setPrefsSaved] = useState(false);

  // Password change
  const [currentPwd, setCurrentPwd] = useState("");
  const [newPwd, setNewPwd] = useState("");
  const [pwdMsg, setPwdMsg] = useState("");

  const savePreferences = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.patch("/api/profile/preferences", {
      daily_study_hours: dailyHours,
      gate_status: gateStatus,
      placement_goals: placementGoals,
      notifications_enabled: notificationsEnabled,
      daily_reminder_time: reminderTime,
      theme,
    });
    await refreshUser();
    setPrefsSaved(true);
    setTimeout(() => setPrefsSaved(false), 2000);
  };

  const handlePasswordChange = async (e: React.FormEvent) => {
    e.preventDefault();
    setPwdMsg("");
    try {
      const res = await api.post<{ message: string }>("/api/profile/change-password", {
        current_password: currentPwd,
        new_password: newPwd,
      });
      setPwdMsg(res.message);
      setCurrentPwd("");
      setNewPwd("");
    } catch (err) {
      setPwdMsg(err instanceof ApiError ? err.message : "Password change failed.");
    }
  };

  const handleExport = async () => {
    const data = await api.get<unknown>("/api/profile/export");
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `preppilot-export-${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold sm:text-3xl">Settings &amp; Preferences</h1>
        <p className="mt-1 text-sm text-[var(--text-secondary)]">
          Adjust study targets, theme, notifications, account security, and export your learning history.
        </p>
      </div>

      <form onSubmit={savePreferences} className="aurora-card space-y-5 p-6">
        <h2 className="font-display text-lg font-bold">Learning &amp; Theme Preferences</h2>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">Daily Study Target (hrs)</label>
            <input
              type="number"
              min={1}
              max={14}
              value={dailyHours}
              onChange={(e) => setDailyHours(Number(e.target.value))}
              className="input-field text-sm"
            />
          </div>
          <div>
            <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">GATE Status</label>
            <input value={gateStatus} onChange={(e) => setGateStatus(e.target.value)} className="input-field text-sm" />
          </div>
          <div>
            <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">Placement Goal</label>
            <input value={placementGoals} onChange={(e) => setPlacementGoals(e.target.value)} className="input-field text-sm" />
          </div>
          <div>
            <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">Daily Reminder Time</label>
            <input type="time" value={reminderTime} onChange={(e) => setReminderTime(e.target.value)} className="input-field text-sm" />
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl bg-[var(--bg-elevated)] p-4">
          <div className="flex items-center gap-3">
            <span className="text-xs font-medium">Theme Mode:</span>
            <button
              type="button"
              onClick={() => setTheme("dark")}
              className={`rounded-lg px-3 py-1 text-xs font-semibold ${
                theme === "dark" ? "bg-[#7865F5] text-white" : "bg-[var(--bg-surface)]"
              }`}
            >
              Midnight Aurora (Dark)
            </button>
            <button
              type="button"
              onClick={() => setTheme("light")}
              className={`rounded-lg px-3 py-1 text-xs font-semibold ${
                theme === "light" ? "bg-[#7865F5] text-white" : "bg-[var(--bg-surface)]"
              }`}
            >
              Light Mode
            </button>
          </div>

          <label className="flex items-center gap-2 text-xs">
            <input
              type="checkbox"
              checked={notificationsEnabled}
              onChange={(e) => setNotificationsEnabled(e.target.checked)}
              className="h-4 w-4 accent-[#35D6C0]"
            />
            <span>Enable Daily AI Mission notifications</span>
          </label>
        </div>

        <div className="flex items-center gap-3">
          <button type="submit" className="btn-primary inline-flex items-center gap-2 px-5 py-2.5 text-sm">
            <Save className="h-4 w-4" /> Save Settings
          </button>
          {prefsSaved && (
            <span className="inline-flex items-center gap-1 text-xs text-[#35D6C0]">
              <CheckCircle2 className="h-4 w-4" /> Preferences updated
            </span>
          )}
        </div>
      </form>

      <form onSubmit={handlePasswordChange} className="aurora-card space-y-4 p-6">
        <h2 className="font-display text-lg font-bold">Account Security</h2>
        <div className="grid gap-4 sm:grid-cols-2">
          <input
            type="password"
            required
            value={currentPwd}
            onChange={(e) => setCurrentPwd(e.target.value)}
            placeholder="Current password"
            className="input-field text-sm"
          />
          <input
            type="password"
            required
            minLength={8}
            value={newPwd}
            onChange={(e) => setNewPwd(e.target.value)}
            placeholder="New password (min 8 chars)"
            className="input-field text-sm"
          />
        </div>
        {pwdMsg && <p className="text-xs text-[#35D6C0]">{pwdMsg}</p>}
        <button type="submit" className="btn-primary inline-flex items-center gap-2 px-4 py-2 text-xs">
          <KeyRound className="h-3.5 w-3.5" /> Update Password
        </button>
      </form>

      <div className="aurora-card flex flex-col items-start justify-between gap-4 p-6 sm:flex-row sm:items-center">
        <div>
          <h2 className="font-display text-lg font-bold">Data Export</h2>
          <p className="text-xs text-[var(--text-secondary)]">
            Download a complete JSON archive of your topics, notes, daily tasks, assignments, projects, and sessions.
          </p>
        </div>
        <button onClick={handleExport} className="inline-flex items-center gap-2 rounded-xl border border-[#35D6C0]/40 bg-[#35D6C0]/15 px-4 py-2.5 text-xs font-semibold text-[#35D6C0]">
          <Download className="h-4 w-4" /> Export JSON
        </button>
      </div>
    </div>
  );
}
