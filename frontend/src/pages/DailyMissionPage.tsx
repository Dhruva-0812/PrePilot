import React, { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  AlertTriangle,
  ArrowRight,
  BookOpenCheck,
  Calendar,
  CheckCircle2,
  Clock,
  Layers,
  Loader2,
  Lock,
  Play,
  RefreshCw,
  RotateCcw,
  Sparkles,
  Unlock,
} from "lucide-react";
import { api } from "../lib/api";
import type {
  DailyPlanBundle,
  DailyTask,
  LearningPlan,
  MasterCurriculumItem,
  ScheduledJobLog,
} from "../types";

interface ScheduleStatus {
  running: boolean;
  timezone: string;
  jobs: { id: string; next_run_time: string | null; trigger: string }[];
}

export default function DailyMissionPage() {
  const [bundle, setBundle] = useState<DailyPlanBundle | null>(null);
  const [curriculum, setCurriculum] = useState<MasterCurriculumItem[]>([]);
  const [history, setHistory] = useState<LearningPlan[]>([]);
  const [jobLogs, setJobLogs] = useState<ScheduledJobLog[]>([]);
  const [schedule, setSchedule] = useState<ScheduleStatus | null>(null);
  const [selectedTrack, setSelectedTrack] = useState<string>("all");
  const [loading, setLoading] = useState(true);
  const [regenerating, setRegenerating] = useState(false);

  const loadAll = useCallback(async () => {
    try {
      const [todayRes, currRes, histRes, logsRes, schedRes] = await Promise.all([
        api.get<DailyPlanBundle>("/api/plans/today"),
        api.get<MasterCurriculumItem[]>("/api/plans/curriculum"),
        api.get<LearningPlan[]>("/api/plans/history?limit=10"),
        api.get<ScheduledJobLog[]>("/api/plans/jobs/logs?limit=8"),
        api.get<ScheduleStatus>("/api/plans/jobs/schedule"),
      ]);
      setBundle(todayRes);
      setCurriculum(currRes);
      setHistory(histRes);
      setJobLogs(logsRes);
      setSchedule(schedRes);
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
      const updated = await api.post<DailyPlanBundle>("/api/plans/generate");
      setBundle(updated);
      const [histRes, logsRes] = await Promise.all([
        api.get<LearningPlan[]>("/api/plans/history?limit=10"),
        api.get<ScheduledJobLog[]>("/api/plans/jobs/logs?limit=8"),
      ]);
      setHistory(histRes);
      setJobLogs(logsRes);
    } finally {
      setRegenerating(false);
    }
  };

  const handleRunDailyJob = async () => {
    setRegenerating(true);
    try {
      await api.post("/api/plans/jobs/run-daily?force=true");
      await loadAll();
    } finally {
      setRegenerating(false);
    }
  };

  const handleTaskStatus = async (taskId: number, status: DailyTask["status"]) => {
    const updated = await api.patch<DailyTask>(`/api/tasks/${taskId}`, {
      status,
      reviewed_manually: true,
    });
    setBundle((prev) =>
      prev ? { ...prev, tasks: prev.tasks.map((t) => (t.id === taskId ? updated : t)) } : prev
    );
  };

  if (loading || !bundle) {
    return (
      <div className="flex h-64 items-center justify-center">
        <Loader2 className="h-7 w-7 animate-spin text-[#7865F5]" />
      </div>
    );
  }

  const { plan, lesson, tasks } = bundle;
  const tracks = Array.from(
    new Map(curriculum.map((c) => [c.track_slug, c.track_title])).entries()
  );
  const filteredCurriculum =
    selectedTrack === "all"
      ? curriculum
      : curriculum.filter((c) => c.track_slug === selectedTrack);

  return (
    <div className="space-y-6">
      {/* Header */}
      <section className="aurora-card relative overflow-hidden p-6">
        <div className="pointer-events-none absolute -right-12 -top-12 h-48 w-48 rounded-full bg-[#35D6C0]/15 blur-3xl" />
        <div className="relative flex flex-col justify-between gap-4 lg:flex-row lg:items-center">
          <div>
            <div className="inline-flex items-center gap-2 rounded-full bg-[#7865F5]/15 px-3 py-1 font-mono text-xs text-[#7865F5] dark:text-[#b7adff]">
              <Sparkles className="h-3.5 w-3.5 text-[#35D6C0]" />
              <span>Pipeline 1 · Week {plan.week_number || 1} Active · Daily Learning ({plan.plan_date} IST)</span>
            </div>
            <h1 className="mt-2.5 font-display text-2xl font-bold sm:text-3xl">
              Daily Learning Mission
            </h1>
            <p className="mt-1 max-w-2xl text-sm text-[var(--text-secondary)]">
              {plan.adaptation_summary}
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2.5">
            <Link
              to={`/app/lesson/${plan.id}`}
              className="btn-primary inline-flex items-center gap-2 px-4 py-2.5 text-sm"
            >
              <BookOpenCheck className="h-4 w-4" />
              <span>Open Full Lesson Viewer</span>
              <ArrowRight className="h-4 w-4" />
            </Link>
            <button
              onClick={handleRegenerate}
              disabled={regenerating}
              className="inline-flex items-center gap-2 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-4 py-2.5 text-sm font-medium hover:border-[#7865F5]"
            >
              <RefreshCw className={`h-4 w-4 ${regenerating ? "animate-spin" : ""}`} />
              <span>Adapt &amp; Regenerate</span>
            </button>
          </div>
        </div>
      </section>

      {/* Today's Featured Package Summary */}
      <section className="grid gap-6 xl:grid-cols-12">
        <div className="aurora-card p-6 xl:col-span-7">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--border-subtle)] pb-4">
            <div>
              <span className="rounded-md bg-[#35D6C0]/15 px-2.5 py-1 font-mono text-xs font-semibold text-[#35D6C0]">
                {plan.subject}
              </span>
              <h2 className="mt-2 font-display text-xl font-bold">{plan.topic_title}</h2>
            </div>
            <span className="rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-1 font-mono text-xs text-[var(--text-secondary)]">
              via {plan.generated_via}
            </span>
          </div>

          {lesson && (
            <div className="mt-4 space-y-4">
              <div>
                <h3 className="font-mono text-xs uppercase tracking-wider text-[#35D6C0]">
                  Learning Objectives
                </h3>
                <ul className="mt-2 space-y-1.5 text-sm text-[var(--text-secondary)]">
                  {lesson.learning_objectives.map((obj, idx) => (
                    <li key={idx} className="flex items-start gap-2">
                      <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[#35D6C0]" />
                      <span>{obj}</span>
                    </li>
                  ))}
                </ul>
              </div>

              {lesson.major_project_task?.task_title && (
                <div className="rounded-xl border border-[#7865F5]/30 bg-[#7865F5]/10 p-4">
                  <div className="font-mono text-[11px] uppercase text-[#7865F5] dark:text-[#c0b7ff]">
                    Major Project Task · {lesson.major_project_task.project_name}
                  </div>
                  <div className="mt-1 font-display text-sm font-semibold">
                    {lesson.major_project_task.task_title}
                  </div>
                  <p className="mt-1 text-xs text-[var(--text-secondary)]">
                    {lesson.major_project_task.description}
                  </p>
                </div>
              )}

              <div className="flex flex-wrap gap-2 pt-1">
                <Link
                  to={`/app/lesson/${plan.id}`}
                  className="inline-flex items-center gap-1.5 rounded-xl bg-[#35D6C0]/15 px-3.5 py-2 text-xs font-semibold text-[#35D6C0] hover:bg-[#35D6C0]/25"
                >
                  <BookOpenCheck className="h-3.5 w-3.5" />
                  Read Explanation, Python/C Code &amp; Take Daily Quiz
                </Link>
                {lesson.assessment_score !== null && (
                  <span className="inline-flex items-center gap-1 rounded-xl border border-[#35D6C0]/30 px-3 py-2 font-mono text-xs text-[#35D6C0]">
                    Quiz Score: {lesson.assessment_score}%
                  </span>
                )}
              </div>
            </div>
          )}
        </div>

        {/* Weak Areas, Pending Topics & Scheduler Status */}
        <div className="space-y-4 xl:col-span-5">
          <div className="aurora-card p-5">
            <div className="flex items-center gap-2 font-display text-base font-bold">
              <AlertTriangle className="h-4 w-4 text-[#FFB86B]" />
              <span>Weak Areas &amp; Pending Queue</span>
            </div>
            <div className="mt-3 space-y-3 text-xs">
              <div>
                <div className="font-mono text-[11px] uppercase text-[#FFB86B]">Weak Areas Detected</div>
                {plan.weak_areas.length === 0 ? (
                  <p className="mt-1 text-[var(--text-secondary)]">No weak areas flagged yet.</p>
                ) : (
                  <div className="mt-1.5 flex flex-wrap gap-1.5">
                    {plan.weak_areas.map((w) => (
                      <span
                        key={w}
                        className="rounded-lg border border-[#FFB86B]/30 bg-[#FFB86B]/10 px-2.5 py-1 text-[#FFB86B]"
                      >
                        {w}
                      </span>
                    ))}
                  </div>
                )}
              </div>
              <div>
                <div className="font-mono text-[11px] uppercase text-[#35D6C0]">Next Curriculum Queue</div>
                <ul className="mt-1.5 space-y-1 text-[var(--text-secondary)]">
                  {plan.pending_topics.slice(0, 5).map((pt) => (
                    <li key={pt} className="truncate">
                      • {pt}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </div>

          <div className="aurora-card p-5">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2 font-display text-base font-bold">
                <Clock className="h-4 w-4 text-[#7865F5]" />
                <span>Automated Scheduler ({schedule?.timezone || "Asia/Kolkata"})</span>
              </div>
              <button
                onClick={handleRunDailyJob}
                className="rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 py-1 text-[11px] hover:border-[#7865F5]"
              >
                Run 5 AM Job Now
              </button>
            </div>
            <div className="mt-3 space-y-1.5 text-xs text-[var(--text-secondary)]">
              {(schedule?.jobs || []).map((j) => (
                <div key={j.id} className="flex items-center justify-between rounded-lg bg-[var(--bg-elevated)]/60 px-3 py-1.5">
                  <span className="font-mono text-[11px] text-[var(--text-primary)]">{j.id}</span>
                  <span className="font-mono text-[10px]">
                    {j.next_run_time ? new Date(j.next_run_time).toLocaleString() : "Active"}
                  </span>
                </div>
              ))}
              {jobLogs.length > 0 && (
                <div className="pt-2">
                  <div className="mb-1 font-mono text-[10px] uppercase text-[#35D6C0]">Recent Job Logs</div>
                  {jobLogs.slice(0, 3).map((lg) => (
                    <div key={lg.id} className="flex items-center justify-between py-1 text-[11px]">
                      <span className="truncate">{lg.job_name} ({lg.scheduled_for})</span>
                      <span
                        className={`font-mono ${
                          lg.status === "success" ? "text-[#35D6C0]" : "text-[#FFB86B]"
                        }`}
                      >
                        {lg.status}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </section>

      {/* Today's Scheduled Tasks */}
      <section className="aurora-card p-6">
        <div className="flex items-center justify-between border-b border-[var(--border-subtle)] pb-4">
          <h2 className="font-display text-xl font-bold">Today&apos;s Scheduled Tasks</h2>
          <span className="font-mono text-xs text-[#35D6C0]">
            {tasks.filter((t) => t.status === "completed").length} / {tasks.length} completed
          </span>
        </div>
        <div className="mt-4 grid gap-3 md:grid-cols-2">
          {tasks.map((task) => (
            <div
              key={task.id}
              className="flex flex-col justify-between rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/55 p-4"
            >
              <div>
                <div className="flex flex-wrap items-center gap-2 font-mono text-[11px]">
                  <span className="rounded bg-[#7865F5]/20 px-2 py-0.5 text-[#7865F5] dark:text-[#c0b7ff]">
                    {task.subject}
                  </span>
                  <span className="text-[var(--text-secondary)]">
                    {task.estimated_minutes}m · {task.difficulty}
                  </span>
                  <span
                    className={`ml-auto rounded px-2 py-0.5 ${
                      task.status === "completed"
                        ? "bg-[#35D6C0]/15 text-[#35D6C0]"
                        : task.status === "needs_revision"
                        ? "bg-[#FFB86B]/15 text-[#FFB86B]"
                        : "bg-[var(--bg-surface)] text-[var(--text-secondary)]"
                    }`}
                  >
                    {task.status.replace("_", " ")}
                  </span>
                </div>
                <h3 className="mt-2 font-display text-sm font-semibold">{task.title}</h3>
                <p className="mt-1 text-xs text-[var(--text-secondary)]">{task.ai_rationale}</p>
              </div>

              <div className="mt-3 flex flex-wrap gap-1.5">
                <button
                  onClick={() => handleTaskStatus(task.id, "in_progress")}
                  className="inline-flex items-center gap-1 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-2.5 py-1 text-xs hover:border-[#7865F5]"
                >
                  <Play className="h-3 w-3 text-[#7865F5]" /> Start
                </button>
                <button
                  onClick={() => handleTaskStatus(task.id, "completed")}
                  className="inline-flex items-center gap-1 rounded-lg border border-[#35D6C0]/40 bg-[#35D6C0]/15 px-2.5 py-1 text-xs text-[#35D6C0]"
                >
                  <CheckCircle2 className="h-3 w-3" /> Complete
                </button>
                <button
                  onClick={() => handleTaskStatus(task.id, "needs_revision")}
                  className="inline-flex items-center gap-1 rounded-lg border border-[#FFB86B]/40 bg-[#FFB86B]/10 px-2.5 py-1 text-xs text-[#FFB86B]"
                >
                  <RotateCcw className="h-3 w-3" /> Revise
                </button>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Master Curriculum & Dependency Explorer + Plan History */}
      <section className="grid gap-6 xl:grid-cols-12">
        <div className="aurora-card p-6 xl:col-span-8">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[var(--border-subtle)] pb-4">
            <div className="flex items-center gap-2">
              <Layers className="h-5 w-5 text-[#35D6C0]" />
              <h2 className="font-display text-lg font-bold">Master Curriculum &amp; Dependencies</h2>
            </div>
            <select
              value={selectedTrack}
              onChange={(e) => setSelectedTrack(e.target.value)}
              className="input-field w-auto py-1.5 text-xs"
            >
              <option value="all">All 9 Tracks ({curriculum.length})</option>
              {tracks.map(([slug, title]) => (
                <option key={slug} value={slug}>
                  {title}
                </option>
              ))}
            </select>
          </div>

          <div className="mt-4 max-h-80 space-y-2 overflow-y-auto pr-1">
            {filteredCurriculum.map((item) => (
              <div
                key={item.id}
                className="flex items-center justify-between gap-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/40 px-3.5 py-2.5 text-xs"
              >
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-[10px] text-[#7865F5] dark:text-[#b7adff]">
                      {item.category}
                    </span>
                    <span className="truncate font-semibold">{item.title}</span>
                  </div>
                  {item.unmet_dependencies.length > 0 && (
                    <div className="mt-0.5 font-mono text-[10px] text-[var(--text-secondary)]">
                      Requires: {item.unmet_dependencies.join(", ")}
                    </div>
                  )}
                </div>
                <div className="flex shrink-0 items-center gap-2">
                  {item.unlocked ? (
                    <Unlock className="h-3.5 w-3.5 text-[#35D6C0]" />
                  ) : (
                    <Lock className="h-3.5 w-3.5 text-[var(--text-secondary)]" />
                  )}
                  <span
                    className={`rounded px-2 py-0.5 font-mono text-[10px] ${
                      item.status === "completed"
                        ? "bg-[#35D6C0]/15 text-[#35D6C0]"
                        : "bg-[var(--bg-surface)] text-[var(--text-secondary)]"
                    }`}
                  >
                    {item.status}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="aurora-card p-6 xl:col-span-4">
          <div className="flex items-center gap-2 border-b border-[var(--border-subtle)] pb-4">
            <Calendar className="h-5 w-5 text-[#7865F5]" />
            <h2 className="font-display text-lg font-bold">Previous Plans</h2>
          </div>
          <div className="mt-4 space-y-2.5">
            {history.map((hp) => (
              <Link
                key={hp.id}
                to={`/app/lesson/${hp.id}`}
                className="block rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/50 p-3 transition hover:border-[#7865F5]"
              >
                <div className="flex items-center justify-between font-mono text-[11px]">
                  <span className="text-[#35D6C0]">{hp.plan_date}</span>
                  <span className="text-[var(--text-secondary)]">{hp.subject}</span>
                </div>
                <div className="mt-1 truncate text-sm font-semibold">{hp.topic_title}</div>
              </Link>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
