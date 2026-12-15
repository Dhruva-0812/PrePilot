import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, BookOpen, CheckCircle2, Clock, Loader2 } from "lucide-react";
import { api } from "../lib/api";
import type { LearningPath } from "../types";

interface LearningHubProps {
  filterCategories?: string[];
  pageTitle?: string;
  pageSubtitle?: string;
}

export default function LearningHubPage({
  filterCategories,
  pageTitle = "Learning Hub",
  pageSubtitle = "Structured curricula across Python, C, DSA, GATE CS 2027, and AI/ML Engineering.",
}: LearningHubProps) {
  const [paths, setPaths] = useState<LearningPath[]>([]);
  const [activeSlug, setActiveSlug] = useState<string>("all");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api
      .get<LearningPath[]>("/api/learning/paths")
      .then((res) => {
        const filtered = filterCategories?.length
          ? res.filter((p) => filterCategories.includes(p.category))
          : res;
        setPaths(filtered);
        setActiveSlug("all");
      })
      .finally(() => setLoading(false));
  }, [filterCategories?.join(",")]);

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
          <h1 className="font-display text-2xl font-bold sm:text-3xl">{pageTitle}</h1>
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

      <div className="space-y-8">
        {visiblePaths.map((path) => (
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
                  <span className="font-mono text-xs text-[var(--text-secondary)]">
                    {path.difficulty} · {path.estimated_hours}h · {path.topics.length} Modules
                  </span>
                </div>
                <h2 className="mt-2 font-display text-2xl font-bold">{path.title}</h2>
                <p className="mt-1 max-w-3xl text-sm text-[var(--text-secondary)]">{path.description}</p>
              </div>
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
            </div>

            <div className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {path.topics.map((topic) => (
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
          </section>
        ))}
      </div>
    </div>
  );
}
