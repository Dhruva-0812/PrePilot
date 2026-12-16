import React, { useCallback, useEffect, useState } from "react";
import { Award, CheckCircle2, FileBarChart2, Loader2, RefreshCw, Sparkles } from "lucide-react";
import { api } from "../lib/api";
import type { WeeklyProgressReport } from "../types";

export default function WeeklyReportPage() {
  const [reports, setReports] = useState<WeeklyProgressReport[]>([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);

  const loadReports = useCallback(async () => {
    try {
      const res = await api.get<WeeklyProgressReport[]>("/api/dsa/reports/weekly");
      setReports(res);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadReports();
  }, [loadReports]);

  const handleGenerateNow = async () => {
    setGenerating(true);
    try {
      await api.post("/api/dsa/reports/weekly/generate");
      await loadReports();
    } finally {
      setGenerating(false);
    }
  };

  if (loading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <Loader2 className="h-7 w-7 animate-spin text-[#7865F5]" />
      </div>
    );
  }

  const latest = reports[0];

  return (
    <div className="space-y-6">
      <section className="aurora-card p-6">
        <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
          <div>
            <div className="inline-flex items-center gap-2 rounded-full bg-[#7865F5]/15 px-3 py-1 font-mono text-xs text-[#7865F5] dark:text-[#b7adff]">
              <Sparkles className="h-3.5 w-3.5 text-[#35D6C0]" />
              <span>Sunday 7:00 PM IST Automated Weekly Progress Report</span>
            </div>
            <h1 className="mt-2 font-display text-2xl font-bold sm:text-3xl">Weekly Progress Report</h1>
            <p className="mt-1 text-sm text-[var(--text-secondary)]">
              Aggregates daily task completion, study hours, DSA acceptance rates, and AI code review scores.
            </p>
          </div>
          <button
            onClick={handleGenerateNow}
            disabled={generating}
            className="btn-primary inline-flex items-center gap-2 px-4 py-2.5 text-xs font-semibold"
          >
            <RefreshCw className={`h-4 w-4 ${generating ? "animate-spin" : ""}`} />
            <span>Refresh Weekly Report</span>
          </button>
        </div>
      </section>

      {latest && (
        <>
          <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="aurora-card p-5">
              <div className="text-xs text-[var(--text-secondary)]">Daily Tasks Done</div>
              <div className="mt-1.5 font-display text-2xl font-bold text-[#35D6C0]">
                {latest.metrics.tasks_completed ?? 0} / {latest.metrics.tasks_total ?? 0}
              </div>
            </div>
            <div className="aurora-card p-5">
              <div className="text-xs text-[var(--text-secondary)]">Logged Study Hours</div>
              <div className="mt-1.5 font-display text-2xl font-bold">
                {latest.metrics.study_hours ?? 0} hrs
              </div>
            </div>
            <div className="aurora-card p-5">
              <div className="text-xs text-[var(--text-secondary)]">DSA Acceptance Rate</div>
              <div className="mt-1.5 font-display text-2xl font-bold text-[#7865F5]">
                {latest.acceptance_rate}%
              </div>
            </div>
            <div className="aurora-card p-5">
              <div className="text-xs text-[var(--text-secondary)]">Avg Code Review Score</div>
              <div className="mt-1.5 font-display text-2xl font-bold text-[#FFB86B]">
                {latest.avg_review_score} / 100
              </div>
            </div>
          </section>

          <section className="grid gap-6 lg:grid-cols-12">
            <div className="aurora-card p-6 lg:col-span-7">
              <div className="flex items-center gap-2">
                <FileBarChart2 className="h-5 w-5 text-[#35D6C0]" />
                <h2 className="font-display text-lg font-bold">
                  Executive Summary ({latest.week_start} → {latest.week_end})
                </h2>
              </div>
              <div className="mt-4 whitespace-pre-line rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/40 p-4 text-sm leading-relaxed text-[var(--text-secondary)]">
                {latest.summary_markdown}
              </div>
            </div>

            <div className="aurora-card p-6 lg:col-span-5">
              <div className="flex items-center gap-2">
                <Award className="h-5 w-5 text-[#FFB86B]" />
                <h2 className="font-display text-lg font-bold">Next-Week Recommendations</h2>
              </div>
              <ul className="mt-4 space-y-2.5 text-sm text-[var(--text-secondary)]">
                {latest.recommendations.map((rec, i) => (
                  <li key={i} className="flex items-start gap-2">
                    <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[#35D6C0]" />
                    <span>{rec}</span>
                  </li>
                ))}
              </ul>
              <div className="mt-5">
                <div className="font-mono text-xs uppercase text-[#FFB86B]">Weak Patterns</div>
                <div className="mt-2 flex flex-wrap gap-1.5">
                  {latest.weak_patterns.map((wp) => (
                    <span
                      key={wp}
                      className="rounded-lg bg-[#FFB86B]/15 px-2.5 py-1 font-mono text-xs text-[#FFB86B]"
                    >
                      {wp}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </section>
        </>
      )}
    </div>
  );
}
