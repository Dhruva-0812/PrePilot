import React, { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  CheckCircle2,
  Code2,
  ExternalLink,
  GitBranch,
  Loader2,
  RefreshCw,
  Sparkles,
  Target,
} from "lucide-react";
import { api } from "../lib/api";
import type { DSAAttempt, DSAProblem, WeeklyDSAAssignment } from "../types";

const REVIEW_STATUSES: DSAAttempt["review_status"][] = [
  "not_reviewed",
  "needs_review",
  "reviewed",
  "mastered",
];

export default function WeeklyDSAPage() {
  const [assignment, setAssignment] = useState<WeeklyDSAAssignment | null>(null);
  const [bank, setBank] = useState<DSAProblem[]>([]);
  const [loading, setLoading] = useState(true);
  const [regenerating, setRegenerating] = useState(false);
  const [showBank, setShowBank] = useState(false);

  const loadAll = useCallback(async () => {
    try {
      const [curr, bankRes] = await Promise.all([
        api.get<WeeklyDSAAssignment>("/api/dsa/weekly/current"),
        api.get<DSAProblem[]>("/api/dsa/problem-bank"),
      ]);
      setAssignment(curr);
      setBank(bankRes);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const handleRegenerate = async () => {
    setRegenerating(true);
    try {
      const res = await api.post<WeeklyDSAAssignment>("/api/dsa/weekly/generate");
      setAssignment(res);
    } finally {
      setRegenerating(false);
    }
  };

  const updateAttempt = async (
    attemptId: number,
    patch: Partial<Pick<DSAAttempt, "attempts" | "accepted" | "time_taken_minutes" | "hints_used" | "review_status">>
  ) => {
    const updated = await api.patch<DSAAttempt>(`/api/dsa/attempts/${attemptId}`, patch);
    setAssignment((prev) =>
      prev
        ? {
            ...prev,
            attempts: prev.attempts.map((a) => (a.id === attemptId ? updated : a)),
          }
        : prev
    );
  };

  if (loading || !assignment) {
    return (
      <div className="flex h-64 items-center justify-center">
        <Loader2 className="h-7 w-7 animate-spin text-[#7865F5]" />
      </div>
    );
  }

  const dist = assignment.difficulty_distribution || { easy: 30, medium: 50, hard: 20 };
  const solvedCount = assignment.attempts.filter((a) => a.accepted).length;

  return (
    <div className="space-y-6">
      {/* Header */}
      <section className="aurora-card p-6">
        <div className="flex flex-col justify-between gap-4 lg:flex-row lg:items-center">
          <div>
            <div className="inline-flex items-center gap-2 rounded-full bg-[#7865F5]/15 px-3 py-1 font-mono text-xs text-[#7865F5] dark:text-[#b7adff]">
              <Sparkles className="h-3.5 w-3.5 text-[#35D6C0]" />
              <span>Pipeline 3 · Sunday 6:00 PM IST Adaptive DSA Generator</span>
            </div>
            <h1 className="mt-2 font-display text-2xl font-bold sm:text-3xl">{assignment.title}</h1>
            <p className="mt-1 text-sm text-[var(--text-secondary)]">
              {assignment.week_start} to {assignment.week_end} · {assignment.adaptation_notes}
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2.5">
            <Link
              to="/app/weekly-report"
              className="rounded-xl border border-[#35D6C0]/40 bg-[#35D6C0]/10 px-4 py-2 text-xs font-semibold text-[#35D6C0]"
            >
              View Weekly Report →
            </Link>
            <button
              onClick={handleRegenerate}
              disabled={regenerating}
              className="btn-primary inline-flex items-center gap-2 px-4 py-2 text-xs font-semibold"
            >
              <RefreshCw className={`h-4 w-4 ${regenerating ? "animate-spin" : ""}`} />
              <span>Adapt Weekly Set</span>
            </button>
          </div>
        </div>

        {/* Distribution & Weak Patterns */}
        <div className="mt-5 grid gap-4 md:grid-cols-3">
          <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/60 p-4">
            <div className="font-mono text-[11px] uppercase text-[#35D6C0]">Difficulty Distribution</div>
            <div className="mt-2 flex items-center gap-3 font-mono text-sm font-bold">
              <span className="text-[#35D6C0]">{dist.easy}% Easy</span>
              <span className="text-[#7865F5]">{dist.medium}% Med</span>
              <span className="text-[#FFB86B]">{dist.hard}% Hard</span>
            </div>
          </div>

          <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/60 p-4">
            <div className="font-mono text-[11px] uppercase text-[#FFB86B]">Weak Patterns Targeted</div>
            <div className="mt-2 flex flex-wrap gap-1.5">
              {assignment.weak_patterns.map((wp) => (
                <span
                  key={wp}
                  className="rounded-md bg-[#FFB86B]/15 px-2 py-0.5 font-mono text-[11px] text-[#FFB86B]"
                >
                  {wp}
                </span>
              ))}
            </div>
          </div>

          <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/60 p-4">
            <div className="font-mono text-[11px] uppercase text-[#7865F5]">Weekly Progress</div>
            <div className="mt-2 flex items-center gap-2 font-display text-2xl font-bold">
              <Target className="h-5 w-5 text-[#35D6C0]" />
              <span>
                {solvedCount} / {assignment.attempts.length} Accepted
              </span>
            </div>
          </div>
        </div>
      </section>

      {/* Problem List & Attempt Tracker */}
      <section className="aurora-card p-6">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--border-subtle)] pb-4">
          <div className="flex items-center gap-2">
            <GitBranch className="h-5 w-5 text-[#7865F5]" />
            <h2 className="font-display text-xl font-bold">Weekly Problem Set</h2>
          </div>
          <button
            onClick={() => setShowBank((v) => !v)}
            className="rounded-xl border border-[var(--border-subtle)] px-3 py-1.5 text-xs hover:border-[#7865F5]"
          >
            {showBank ? "Hide Verified Problem Bank" : `Browse Curated Bank (${bank.length})`}
          </button>
        </div>

        <div className="mt-4 space-y-3">
          {assignment.attempts.map((att) => {
            const diffColor =
              att.difficulty === "Easy"
                ? "bg-[#35D6C0]/15 text-[#35D6C0]"
                : att.difficulty === "Hard"
                ? "bg-[#FFB86B]/15 text-[#FFB86B]"
                : "bg-[#7865F5]/20 text-[#7865F5] dark:text-[#c0b7ff]";
            return (
              <div
                key={att.id}
                className="flex flex-col justify-between gap-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/50 p-4 lg:flex-row lg:items-center"
              >
                <div className="space-y-1">
                  <div className="flex flex-wrap items-center gap-2 font-mono text-[11px]">
                    <span className={`rounded px-2 py-0.5 font-semibold ${diffColor}`}>
                      {att.difficulty}
                    </span>
                    <span className="rounded bg-[var(--bg-surface)] px-2 py-0.5 text-[var(--text-secondary)]">
                      {att.topic} · {att.pattern}
                    </span>
                    <span className="rounded bg-[var(--bg-surface)] px-2 py-0.5 text-[#35D6C0]">
                      {att.platform}
                    </span>
                  </div>
                  <div className="flex flex-wrap items-center gap-2.5">
                    <h3 className="font-display text-base font-semibold">{att.problem_name}</h3>
                    {att.url && (
                      <a
                        href={att.url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 text-xs text-[#7865F5] hover:underline"
                      >
                        Official Link <ExternalLink className="h-3 w-3" />
                      </a>
                    )}
                    <Link
                      to="/app/code-lab"
                      className="inline-flex items-center gap-1 text-xs text-[#35D6C0] hover:underline"
                    >
                      <Code2 className="h-3 w-3" /> Open Code Lab
                    </Link>
                  </div>
                </div>

                {/* Tracking Controls */}
                <div className="flex flex-wrap items-center gap-2 text-xs">
                  <label className="flex items-center gap-1 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-2 py-1">
                    <span className="text-[10px] text-[var(--text-secondary)]">Attempts</span>
                    <input
                      type="number"
                      min={0}
                      max={99}
                      value={att.attempts}
                      onChange={(e) => updateAttempt(att.id, { attempts: Number(e.target.value) })}
                      className="w-10 bg-transparent text-center font-mono outline-none"
                    />
                  </label>
                  <label className="flex items-center gap-1 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-2 py-1">
                    <span className="text-[10px] text-[var(--text-secondary)]">Mins</span>
                    <input
                      type="number"
                      min={0}
                      max={600}
                      value={att.time_taken_minutes}
                      onChange={(e) =>
                        updateAttempt(att.id, { time_taken_minutes: Number(e.target.value) })
                      }
                      className="w-12 bg-transparent text-center font-mono outline-none"
                    />
                  </label>
                  <label className="flex items-center gap-1 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-2 py-1">
                    <span className="text-[10px] text-[var(--text-secondary)]">Hints</span>
                    <input
                      type="number"
                      min={0}
                      max={20}
                      value={att.hints_used}
                      onChange={(e) => updateAttempt(att.id, { hints_used: Number(e.target.value) })}
                      className="w-10 bg-transparent text-center font-mono outline-none"
                    />
                  </label>

                  <select
                    value={att.review_status}
                    onChange={(e) =>
                      updateAttempt(att.id, {
                        review_status: e.target.value as DSAAttempt["review_status"],
                      })
                    }
                    className="input-field w-auto py-1 text-xs"
                  >
                    {REVIEW_STATUSES.map((rs) => (
                      <option key={rs} value={rs}>
                        {rs.replace("_", " ")}
                      </option>
                    ))}
                  </select>

                  <button
                    onClick={() =>
                      updateAttempt(att.id, {
                        accepted: !att.accepted,
                        attempts: Math.max(1, att.attempts),
                      })
                    }
                    className={`inline-flex items-center gap-1 rounded-xl px-3 py-1.5 font-semibold ${
                      att.accepted
                        ? "bg-[#35D6C0] text-slate-950"
                        : "border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-secondary)]"
                    }`}
                  >
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    <span>{att.accepted ? "Accepted" : "Mark Accepted"}</span>
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {showBank && (
        <section className="aurora-card p-6">
          <h2 className="font-display text-lg font-bold">Verified Curated DSA Problem Bank</h2>
          <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {bank.map((p) => (
              <div
                key={p.id}
                className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/40 p-3.5 text-xs"
              >
                <div className="flex items-center justify-between font-mono text-[10px]">
                  <span className="text-[#35D6C0]">{p.platform}</span>
                  <span>
                    {p.difficulty} · {p.pattern}
                  </span>
                </div>
                <div className="mt-1 font-semibold">{p.title}</div>
                <p className="mt-1 text-[var(--text-secondary)]">{p.summary}</p>
                {p.url && (
                  <a
                    href={p.url}
                    target="_blank"
                    rel="noreferrer"
                    className="mt-2 inline-flex items-center gap-1 text-[#7865F5] hover:underline"
                  >
                    Open Official Problem <ExternalLink className="h-3 w-3" />
                  </a>
                )}
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
