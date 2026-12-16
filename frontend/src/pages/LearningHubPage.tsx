import React, { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  BookOpen,
  CheckCircle2,
  Clock,
  Loader2,
  Lock,
  Sparkles,
  Unlock,
} from "lucide-react";
import { api } from "../lib/api";
import type { CourseWeekHistory, LearningPath } from "../types";

interface LearningHubProps {
  filterCategories?: string[];
  pageTitle?: string;
  pageSubtitle?: string;
}

export default function LearningHubPage({
  filterCategories,
  pageTitle = "Learning Hub",
  pageSubtitle = "One active week at a time across Python, C, DSA, GATE CS 2027, and AI/ML Engineering.",
}: LearningHubProps) {
  const [paths, setPaths] = useState<LearningPath[]>([]);
  const [histories, setHistories] = useState<Record<number, CourseWeekHistory>>({});
  const [activeSlug, setActiveSlug] = useState<string>("all");
  const [loading, setLoading] = useState(true);
  const [busyCourseId, setBusyCourseId] = useState<number | null>(null);
  const [actionMsg, setActionMsg] = useState<string>("");

  const loadPaths = useCallback(async () => {
    setLoading(true);
    try {
      const res = await api.get<LearningPath[]>("/api/learning/paths");
      const filtered = filterCategories?.length
        ? res.filter((p) => filterCategories.includes(p.category))
        : res;
      setPaths(filtered);
      const histEntries = await Promise.all(
        filtered.map(async (p) => {
          const h = await api.get<CourseWeekHistory>(`/api/courses/${p.id}/weeks/history`);
          return [p.id, h] as const;
        })
      );
      setHistories(Object.fromEntries(histEntries));
      setActiveSlug("all");
    } finally {
      setLoading(false);
    }
  }, [filterCategories?.join(",")]);

  useEffect(() => {
    loadPaths();
  }, [loadPaths]);

  const handleCompleteReviewAndRelease = async (path: LearningPath) => {
    const hist = histories[path.id];
    const activeWk = hist?.active_week;
    if (!activeWk) return;
    setBusyCourseId(path.id);
    setActionMsg("");
    try {
      if (activeWk.status !== "COMPLETED") {
        await api.post(`/api/weeks/${activeWk.id}/complete-review`, {
          review_notes: `Completed review for Week ${activeWk.week_number}`,
        });
      }
      const nextWk = await api.post(`/api/weeks/${activeWk.id}/release-next`);
      setActionMsg(`Unlocked Week ${(nextWk as { week_number: number }).week_number} for ${path.title}!`);
      await loadPaths();
    } catch (err: unknown) {
      setActionMsg(err instanceof Error ? err.message : "Unable to release next week.");
    } finally {
      setBusyCourseId(null);
    }
  };

  if (loading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <Loader2 className="h-7 w-7 animate-spin text-[#7865F5]" />
      </div>
    );
  }

  const visiblePaths = activeSlug === "all" ? paths : paths.filter((p) => p.slug === activeSlug);

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <div className="inline-flex items-center gap-2 rounded-full bg-[#35D6C0]/15 px-3 py-1 font-mono text-[11px] text-[#35D6C0]">
            <Sparkles className="h-3.5 w-3.5" />
            <span>One-Week-at-a-Time Mode · Future Weeks Locked Until Reviewed</span>
          </div>
          <h1 className="mt-2 font-display text-2xl font-bold sm:text-3xl">{pageTitle}</h1>
          <p className="mt-1 text-sm text-[var(--text-secondary)]">{pageSubtitle}</p>
        </div>

        {paths.length > 1 && (
          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => setActiveSlug("all")}
              className={`rounded-xl px-3.5 py-1.5 text-xs font-semibold transition ${
                activeSlug === "all"
                  ? "bg-[#7865F5] text-white"
                  : "border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-secondary)]"
              }`}
            >
              All Tracks ({paths.length})
            </button>
            {paths.map((p) => (
              <button
                key={p.slug}
                onClick={() => setActiveSlug(p.slug)}
                className={`rounded-xl px-3.5 py-1.5 text-xs font-semibold transition ${
                  activeSlug === p.slug
                    ? "bg-[#7865F5] text-white"
                    : "border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-secondary)]"
                }`}
              >
                {p.title}
              </button>
            ))}
          </div>
        )}
      </div>

      {actionMsg && (
        <div className="rounded-xl border border-[#35D6C0]/40 bg-[#35D6C0]/10 px-4 py-2.5 text-xs text-[#35D6C0]">
          {actionMsg}
        </div>
      )}

      <div className="space-y-8">
        {visiblePaths.map((path) => {
          const hist = histories[path.id];
          const activeWeek = hist?.active_week;
          const activeWeekNo = activeWeek?.week_number ?? path.active_week_number ?? 1;
          const unlockedTopics = path.topics.filter((t) => !t.locked);
          const lockedWeeks = hist?.locked_weeks || [];
          const hasNextLocked = lockedWeeks.length > 0;
          const allActiveTopicsDone =
            unlockedTopics.filter((t) => t.week_number === activeWeekNo).every((t) => t.status === "completed") &&
            unlockedTopics.some((t) => t.week_number === activeWeekNo);

          return (
            <section key={path.id} className="aurora-card p-6">
              <div className="flex flex-col justify-between gap-4 border-b border-[var(--border-subtle)] pb-5 md:flex-row md:items-center">
                <div>
                  <div className="flex flex-wrap items-center gap-2.5">
                    <span
                      className="rounded-lg px-2.5 py-1 font-mono text-xs font-semibold"
                      style={{ backgroundColor: `${path.accent_color}22`, color: path.accent_color }}
                    >
                      {path.category.toUpperCase()}
                    </span>
                    <span className="rounded-lg bg-[#35D6C0]/15 px-2.5 py-1 font-mono text-xs font-semibold text-[#35D6C0]">
                      Active: Week {activeWeekNo} ({activeWeek?.status || path.active_week_status || "PUBLISHED"})
                    </span>
                    <span className="font-mono text-xs text-[var(--text-secondary)]">
                      {unlockedTopics.length} Unlocked · {lockedWeeks.length} Locked Future Weeks
                    </span>
                  </div>
                  <h2 className="mt-2 font-display text-2xl font-bold">{path.title}</h2>
                  <p className="mt-1 max-w-3xl text-sm text-[var(--text-secondary)]">{path.description}</p>
                </div>

                <div className="flex flex-col items-start gap-2 md:items-end">
                  <div className="w-full md:w-52">
                    <div className="flex justify-between text-xs font-medium">
                      <span>Completion</span>
                      <span className="font-mono text-[#35D6C0]">{path.completion_percent}%</span>
                    </div>
                    <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-[var(--bg-elevated)]">
                      <div
                        className="h-full rounded-full transition-all"
                        style={{ width: `${path.completion_percent}%`, backgroundColor: path.accent_color }}
                      />
                    </div>
                  </div>

                  {activeWeek && hasNextLocked && (
                    <button
                      onClick={() => handleCompleteReviewAndRelease(path)}
                      disabled={busyCourseId === path.id}
                      className="inline-flex items-center gap-1.5 rounded-xl border border-[#7865F5]/40 bg-[#7865F5]/15 px-3.5 py-2 text-xs font-semibold text-[#7865F5] dark:text-[#c0b7ff] hover:bg-[#7865F5]/25"
                    >
                      {busyCourseId === path.id ? (
                        <Loader2 className="h-3.5 w-3.5 animate-spin" />
                      ) : (
                        <Unlock className="h-3.5 w-3.5" />
                      )}
                      <span>
                        {allActiveTopicsDone
                          ? `Complete Week ${activeWeekNo} Review & Unlock Week ${activeWeekNo + 1}`
                          : `Review Week ${activeWeekNo} & Release Week ${activeWeekNo + 1}`}
                      </span>
                    </button>
                  )}
                </div>
              </div>

              {/* Active / Unlocked Week Topics ONLY */}
              <div className="mt-5">
                <div className="mb-3 font-mono text-xs uppercase tracking-wider text-[#35D6C0]">
                  Published Week Content (Up to Week {activeWeekNo})
                </div>
                <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  {unlockedTopics.map((topic) => (
                    <Link
                      key={topic.id}
                      to={`/app/topic/${topic.slug}`}
                      className="group flex flex-col justify-between rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/65 p-4 transition hover:-translate-y-0.5 hover:border-[#7865F5]/60"
                    >
                      <div>
                        <div className="flex items-center justify-between text-[11px] font-mono text-[var(--text-secondary)]">
                          <span>WEEK {topic.week_number}</span>
                          <span
                            className={`rounded px-2 py-0.5 ${
                              topic.difficulty === "Hard"
                                ? "bg-[#FFB86B]/15 text-[#FFB86B]"
                                : topic.difficulty === "Medium"
                                ? "bg-[#7865F5]/15 text-[#7865F5] dark:text-[#b7adff]"
                                : "bg-[#35D6C0]/15 text-[#35D6C0]"
                            }`}
                          >
                            {topic.difficulty}
                          </span>
                        </div>
                        <h3 className="mt-2 font-display text-base font-semibold group-hover:text-[#7865F5] dark:group-hover:text-[#35D6C0]">
                          {topic.title}
                        </h3>
                        {topic.prerequisites.length > 0 && (
                          <p className="mt-1.5 text-[11px] text-[var(--text-secondary)]">
                            Prereq: {topic.prerequisites.join(", ")}
                          </p>
                        )}
                      </div>

                      <div className="mt-4 flex items-center justify-between border-t border-[var(--border-subtle)] pt-3 text-xs">
                        <div className="flex items-center gap-3 text-[var(--text-secondary)]">
                          <span className="inline-flex items-center gap-1">
                            <Clock className="h-3.5 w-3.5" /> {topic.estimated_minutes}m
                          </span>
                          {topic.status === "completed" ? (
                            <span className="inline-flex items-center gap-1 text-[#35D6C0]">
                              <CheckCircle2 className="h-3.5 w-3.5" /> Done
                            </span>
                          ) : (
                            <span className="inline-flex items-center gap-1">
                              <BookOpen className="h-3.5 w-3.5" /> {topic.completion_percent}%
                            </span>
                          )}
                        </div>
                        <ArrowRight className="h-4 w-4 text-[#7865F5] transition-transform group-hover:translate-x-0.5" />
                      </div>
                    </Link>
                  ))}
                </div>
              </div>

              {/* Lightweight Locked Future Weeks Roadmap (No generated lesson content) */}
              {lockedWeeks.length > 0 && (
                <div className="mt-6 border-t border-[var(--border-subtle)] pt-4">
                  <div className="mb-3 flex items-center gap-2 font-mono text-xs uppercase tracking-wider text-[var(--text-secondary)]">
                    <Lock className="h-3.5 w-3.5" />
                    <span>Locked Future Weeks Roadmap (Outline Only — Generated On Release)</span>
                  </div>
                  <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                    {lockedWeeks.map((lw) => (
                      <div
                        key={lw.week_number}
                        className="rounded-xl border border-dashed border-[var(--border-subtle)] bg-[var(--bg-surface)]/50 p-3.5 opacity-75"
                      >
                        <div className="flex items-center justify-between font-mono text-[11px] text-[var(--text-secondary)]">
                          <span>WEEK {lw.week_number}</span>
                          <span className="inline-flex items-center gap-1 rounded bg-[var(--bg-elevated)] px-2 py-0.5">
                            <Lock className="h-3 w-3" /> LOCKED
                          </span>
                        </div>
                        <ul className="mt-2 space-y-1 text-xs text-[var(--text-secondary)]">
                          {lw.outline_topics.map((ot) => (
                            <li key={ot.slug} className="truncate">
                              • {ot.title}
                            </li>
                          ))}
                        </ul>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </section>
          );
        })}
      </div>
    </div>
  );
}
