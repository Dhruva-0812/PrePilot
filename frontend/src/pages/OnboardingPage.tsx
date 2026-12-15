import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { ArrowRight, BrainCircuit, Loader2, Sparkles } from "lucide-react";
import { api, ApiError } from "../lib/api";
import { useAuth } from "../context/AuthContext";
import type { User } from "../types";

const PREF_OPTIONS = [
  "Visual Explanations",
  "Code-First Labs",
  "GATE PYQ Practice",
  "Gemini Video Walkthroughs",
  "Project-Based Learning",
];

export default function OnboardingPage() {
  const navigate = useNavigate();
  const { refreshUser } = useAuth();
  const [programmingExperience, setProgrammingExperience] = useState("Intermediate");
  const [preferredLanguages, setPreferredLanguages] = useState<string[]>(["Python", "C"]);
  const [dsaLevel, setDsaLevel] = useState("Intermediate");
  const [gateStatus, setGateStatus] = useState("Preparing for GATE 2027 CS");
  const [placementGoals, setPlacementGoals] = useState("Product Engineering & AI/ML Roles");
  const [learningPreferences, setLearningPreferences] = useState<string[]>([
    "Visual Explanations",
    "Code-First Labs",
    "GATE PYQ Practice",
  ]);
  const [dailyStudyHours, setDailyStudyHours] = useState(4);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const toggle = (arr: string[], setArr: (v: string[]) => void, item: string) => {
    setArr(arr.includes(item) ? arr.filter((x) => x !== item) : [...arr, item]);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      await api.post<User>("/api/profile/onboarding", {
        programming_experience: programmingExperience,
        preferred_languages: preferredLanguages.length ? preferredLanguages : ["Python", "C"],
        dsa_level: dsaLevel,
        gate_status: gateStatus,
        placement_goals: placementGoals,
        learning_preferences: learningPreferences.length ? learningPreferences : ["Visual Explanations"],
        daily_study_hours: dailyStudyHours,
      });
      await refreshUser();
      navigate("/app/dashboard");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not save onboarding calibration.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen aurora-grid-bg px-4 py-10 sm:px-6">
      <div className="mx-auto max-w-3xl">
        <div className="mb-8 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-[#7865F5] to-[#35D6C0] text-white">
              <Sparkles className="h-5 w-5" />
            </div>
            <span className="font-display text-xl font-bold">PrepPilot Calibration</span>
          </div>
          <span className="rounded-full bg-[#7865F5]/15 px-3 py-1 font-mono text-xs text-[#7865F5] dark:text-[#b7adff]">
            Personalized AI Engine Setup
          </span>
        </div>

        <form onSubmit={handleSubmit} className="aurora-card space-y-6 p-6 sm:p-8">
          <div>
            <h1 className="font-display text-2xl font-bold sm:text-3xl">Calibrate Your Learning Roadmap</h1>
            <p className="mt-1.5 text-sm text-[var(--text-secondary)]">
              PrepPilot generates your initial Daily AI Mission, GATE/DSA pacing, and project targets from these preferences. You can update them anytime in Settings.
            </p>
          </div>

          {error && <div className="rounded-xl border border-red-500/40 bg-red-500/10 p-3 text-sm text-red-400">{error}</div>}

          <div className="grid gap-5 sm:grid-cols-2">
            <div>
              <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">Programming Experience</label>
              <select
                value={programmingExperience}
                onChange={(e) => setProgrammingExperience(e.target.value)}
                className="input-field text-sm"
              >
                <option>Beginner</option>
                <option>Intermediate</option>
                <option>Advanced</option>
              </select>
            </div>
            <div>
              <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">Current DSA Level</label>
              <select value={dsaLevel} onChange={(e) => setDsaLevel(e.target.value)} className="input-field text-sm">
                <option>Beginner (Arrays & Loops)</option>
                <option>Intermediate</option>
                <option>Advanced (Graphs & DP)</option>
              </select>
            </div>
            <div>
              <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">GATE Preparation Status</label>
              <select value={gateStatus} onChange={(e) => setGateStatus(e.target.value)} className="input-field text-sm">
                <option>Preparing for GATE 2027 CS</option>
                <option>Preparing for GATE 2027 DA</option>
                <option>Early Foundation</option>
                <option>Not Preparing for GATE</option>
              </select>
            </div>
            <div>
              <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">Placement Goals</label>
              <input
                type="text"
                required
                value={placementGoals}
                onChange={(e) => setPlacementGoals(e.target.value)}
                className="input-field text-sm"
              />
            </div>
          </div>

          <div>
            <label className="mb-2 block text-xs font-medium text-[var(--text-secondary)]">Preferred Languages</label>
            <div className="flex flex-wrap gap-2">
              {["Python", "C", "C++", "Java", "SQL"].map((lang) => {
                const active = preferredLanguages.includes(lang);
                return (
                  <button
                    type="button"
                    key={lang}
                    onClick={() => toggle(preferredLanguages, setPreferredLanguages, lang)}
                    className={`rounded-xl border px-3.5 py-1.5 font-mono text-xs font-medium ${
                      active
                        ? "border-[#35D6C0] bg-[#35D6C0]/15 text-[#35D6C0]"
                        : "border-[var(--border-subtle)] bg-[var(--bg-elevated)] text-[var(--text-secondary)]"
                    }`}
                  >
                    {lang}
                  </button>
                );
              })}
            </div>
          </div>

          <div>
            <label className="mb-2 block text-xs font-medium text-[var(--text-secondary)]">Learning Style Preferences</label>
            <div className="flex flex-wrap gap-2">
              {PREF_OPTIONS.map((pref) => {
                const active = learningPreferences.includes(pref);
                return (
                  <button
                    type="button"
                    key={pref}
                    onClick={() => toggle(learningPreferences, setLearningPreferences, pref)}
                    className={`rounded-xl border px-3.5 py-1.5 text-xs font-medium ${
                      active
                        ? "border-[#7865F5] bg-[#7865F5]/20 text-[#7865F5] dark:text-white"
                        : "border-[var(--border-subtle)] bg-[var(--bg-elevated)] text-[var(--text-secondary)]"
                    }`}
                  >
                    {pref}
                  </button>
                );
              })}
            </div>
          </div>

          <div>
            <div className="mb-2 flex items-center justify-between">
              <label className="text-xs font-medium text-[var(--text-secondary)]">Available Daily Study Hours</label>
              <span className="font-mono text-sm font-bold text-[#35D6C0]">{dailyStudyHours} hrs / day</span>
            </div>
            <input
              type="range"
              min={1}
              max={10}
              value={dailyStudyHours}
              onChange={(e) => setDailyStudyHours(Number(e.target.value))}
              className="w-full accent-[#7865F5]"
            />
          </div>

          <button type="submit" disabled={loading} className="btn-primary flex w-full items-center justify-center gap-2 py-3.5 text-sm">
            {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <BrainCircuit className="h-4 w-4" />}
            <span>{loading ? "Generating Personalized Dashboard..." : "Generate My Learning Dashboard"}</span>
            {!loading && <ArrowRight className="h-4 w-4" />}
          </button>
        </form>
      </div>
    </div>
  );
}
