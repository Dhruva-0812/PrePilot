import React, { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  AlertCircle,
  ArrowRight,
  CalendarClock,
  CheckCircle2,
  Clock,
  Flame,
  Loader2,
  Play,
  RefreshCw,
  RotateCcw,
  Sparkles,
  StickyNote,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "../lib/api";
import { useAuth } from "../context/AuthContext";
import type { DailyPlanBundle, DailyTask } from "../types";

interface AnalyticsOverview {
  summary: {
    overall_progress: number;
    gate_progress: number;
    dsa_problems_solved: number;
    python_progress: number;
    c_progress: number;
    aiml_projects_completed: number;
    streak_days: number;
    total_study_hours: number;
  };
  daily_study_hours: { date: string; hours: number }[];
  upcoming_deadlines: { id: number; title: string; subject: string; due_date: string; status: string }[];
  today_schedule: { id: number; title: string; event_type: string; subject: string; date: string; start_time: string; end_time: string }[];
  continue_learning: { slug: string; title: string; completion_percent: number; difficulty: string }[];
  recent_activity: { id: number; title: string; subject: string; status: string; date: string }[];
}

const MOTIVATIONS = [
  "Consistency compounds quietly: one rigorous topic and one clean commit today beats cramming next month.",
  "Understand the memory layout in C, express the algorithm cleanly in Python, and verify the invariant.",
  "Every GATE PYQ solved and every mini-project shipped converts theory into permanent engineering intuition.",
];

export default function DashboardPage() {
  const { user } = useAuth();
  const [tasks, setTasks] = useState<DailyTask[]>([]);
  const [dailyBundle, setDailyBundle] = useState<DailyPlanBundle | null>(null);
  const [adaptationSummary, setAdaptationSummary] = useState("");
  const [overview, setOverview] = useState<AnalyticsOverview | null>(null);
  const [loading, setLoading] = useState(true);
  const [regenerating, setRegenerating] = useState(false);
  const [editingNoteId, setEditingNoteId] = useState<number | null>(null);
  const [noteDraft, setNoteDraft] = useState("");

  const loadAll = useCallback(async () => {
    try {
      const [planRes, ovRes] = await Promise.all([
        api.get<DailyPlanBundle>("/api/plans/today"),
        api.get<AnalyticsOverview>("/api/analytics/overview?days=14"),
      ]);
      setDailyBundle(planRes);
      setTasks(planRes.tasks);
      setAdaptationSummary(planRes.plan.adaptation_summary);
      setOverview(ovRes);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const handleTaskStatus = async (taskId: number, status: DailyTask["status"]) => {
    const updated = await api.patch<DailyTask>(`/api/tasks/${taskId}`, {
      status,
      reviewed_manually: true,
    });
    setTasks((prev) => prev.map((t) => (t.id === taskId ? updated : t)));
    const ov = await api.get<AnalyticsOverview>("/api/analytics/overview?days=14");
    setOverview(ov);
  };

  const handleSaveNote = async (taskId: number) => {
    const updated = await api.patch<DailyTask>(`/api/tasks/${taskId}`, { notes: noteDraft });
    setTasks((prev) => prev.map((t) => (t.id === taskId ? updated : t)));
    setEditingNoteId(null);
  };

  const handleRegenerateMission = async () => {
    setRegenerating(true);
    try {
      const res = await api.post<DailyPlanBundle>("/api/plans/generate");
      setDailyBundle(res);
      setTasks(res.tasks);
      setAdaptationSummary(res.plan.adaptation_summary);
    } finally {
      setRegenerating(false);
    }
  };

  const hour = new Date().getHours();
  const greeting = hour < 12 ? "Good morning" : hour < 18 ? "Good afternoon" : "Good evening";
  const dailyQuote = MOTIVATIONS[new Date().getDate() % MOTIVATIONS.length];

  if (loading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <Loader2 className="h-7 w-7 animate-spin text-[#7865F5]" />
      </div>
    );
  }

  const s = overview?.summary;
  const progressCards = [
    { label: "Overall Learning", value: `${s?.overall_progress ?? 0}%`, pct: s?.overall_progress ?? 0, color: "#7865F5" },
    { label: "GATE 2027 Prep", value: `${s?.gate_progress ?? 0}%`, pct: s?.gate_progress ?? 0, color: "#7865F5" },
    { label: "DSA Solved", value: `${s?.dsa_problems_solved ?? 0}`, pct: Math.min(100, (s?.dsa_problems_solved ?? 0) * 5), color: "#35D6C0" },
    { label: "Python Progress", value: `${s?.python_progress ?? 0}%`, pct: s?.python_progress ?? 0, color: "#35D6C0" },
    { label: "C Progress", value: `${s?.c_progress ?? 0}%`, pct: s?.c_progress ?? 0, color: "#FFB86B" },
    { label: "AI/ML Projects", value: `${s?.aiml_projects_completed ?? 0} / 13`, pct: Math.round(((s?.aiml_projects_completed ?? 0) / 13) * 100), color: "#35D6C0" },
    { label: "Current Streak", value: `${s?.streak_days ?? 0} days`, pct: Math.min(100, (s?.streak_days ?? 0) * 10), color: "#FFB86B" },
  ];

  return (
    <div className="space-y-6">
      {/* Welcome Banner */}
      <section className="aurora-card relative overflow-hidden p-6 sm:p-7">
        <div className="pointer-events-none absolute -right-12 -top-12 h-48 w-48 rounded-full bg-[#7865F5]/20 blur-3xl" />
        <div className="relative flex flex-col justify-between gap-4 lg:flex-row lg:items-center">
          <div>
            <div className="inline-flex items-center gap-2 rounded-full bg-[#7865F5]/15 px-3 py-1 font-mono text-xs text-[#7865F5] dark:text-[#b7adff]">
              <Sparkles className="h-3.5 w-3.5 text-[#35D6C0]" />
              <span>Phase: {user?.current_phase || "Foundation & Core Systems"}</span>
            </div>
            <h1 className="mt-2.5 font-display text-2xl font-bold sm:text-3xl">
              {greeting}, {user?.full_name?.split(" ")[0]}
            </h1>
            <p className="mt-1.5 max-w-2xl text-sm text-[var(--text-secondary)]">{dailyQuote}</p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <div className="flex items-center gap-2 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-4 py-2.5">
              <Flame className="h-4 w-4 text-[#FFB86B]" />
              <span className="font-mono text-sm font-bold">{s?.streak_days ?? 0}d streak</span>
            </div>
            <button
              onClick={handleRegenerateMission}
              disabled={regenerating}
              className="btn-primary inline-flex items-center gap-2 px-4 py-2.5 text-sm"
            >
              <RefreshCw className={`h-4 w-4 ${regenerating ? "animate-spin" : ""}`} />
              <span>Adapt Today&apos;s AI Plan</span>
            </button>
          </div>
        </div>
      </section>

      {/* 7 Progress Cards */}
      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-7">
        {progressCards.map((c) => (
          <div key={c.label} className="aurora-card p-4">
            <div className="text-xs font-medium text-[var(--text-secondary)]">{c.label}</div>
            <div className="mt-1.5 font-display text-2xl font-bold">{c.value}</div>
            <div className="mt-3 h-1.5 w-full overflow-hidden rounded-full bg-[var(--bg-elevated)]">
              <div className="h-full rounded-full transition-all" style={{ width: `${c.pct}%`, backgroundColor: c.color }} />
            </div>
          </div>
        ))}
      </section>

      {/* Main Grid: Daily Learning Mission + Right Column */}
      <div className="grid gap-6 xl:grid-cols-12">
        {/* Daily Learning Mission */}
        <section className="aurora-card p-6 xl:col-span-8">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[var(--border-subtle)] pb-4">
            <div>
              <h2 className="font-display text-xl font-bold">Daily Learning Mission</h2>
              <p className="mt-0.5 text-xs text-[var(--text-secondary)]">{adaptationSummary}</p>
            </div>
            <div className="flex items-center gap-3">
              {dailyBundle?.plan && (
                <Link
                  to={`/app/lesson/${dailyBundle.plan.id}`}
                  className="rounded-lg border border-[#35D6C0]/40 bg-[#35D6C0]/10 px-3 py-1 font-mono text-xs font-semibold text-[#35D6C0] hover:bg-[#35D6C0]/20"
                >
                  Open Lesson: {dailyBundle.plan.topic_title.slice(0, 28)}
                </Link>
              )}
              <span className="font-mono text-xs text-[#35D6C0]">
                {tasks.filter((t) => t.status === "completed").length} / {tasks.length} completed
              </span>
            </div>
          </div>

          <div className="mt-4 space-y-3">
            {tasks.length === 0 ? (
              <div className="rounded-xl border border-dashed border-[var(--border-subtle)] p-8 text-center text-sm text-[var(--text-secondary)]">
                No tasks scheduled yet. Click &ldquo;Adapt Today&apos;s AI Plan&rdquo; to generate your mission.
              </div>
            ) : (
              tasks.map((task) => {
                const statusColors: Record<string, string> = {
                  completed: "border-[#35D6C0]/40 bg-[#35D6C0]/10 text-[#35D6C0]",
                  in_progress: "border-[#7865F5]/40 bg-[#7865F5]/10 text-[#7865F5] dark:text-[#b7adff]",
                  needs_revision: "border-[#FFB86B]/40 bg-[#FFB86B]/10 text-[#FFB86B]",
                  pending: "border-[var(--border-subtle)] bg-[var(--bg-elevated)] text-[var(--text-secondary)]",
                };
                return (
                  <div
                    key={task.id}
                    className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/60 p-4 transition hover:border-[#7865F5]/40"
                  >
                    <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-start">
                      <div className="space-y-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="rounded-md bg-[#7865F5]/20 px-2 py-0.5 font-mono text-[11px] font-semibold text-[#7865F5] dark:text-[#c0b7ff]">
                            {task.subject}
                          </span>
                          <span className="rounded-md bg-[var(--bg-surface)] px-2 py-0.5 font-mono text-[11px] text-[var(--text-secondary)]">
                            {task.estimated_minutes}m · {task.difficulty}
                          </span>
                          <span className={`rounded-md border px-2 py-0.5 font-mono text-[11px] ${statusColors[task.status]}`}>
                            {task.status.replace("_", " ")}
                          </span>
                        </div>
                        <h3 className="font-display text-base font-semibold">{task.title}</h3>
                        <p className="text-xs text-[var(--text-secondary)]">Topic: {task.topic_name}</p>
                        {task.notes && editingNoteId !== task.id && (
                          <p className="mt-1 rounded-lg bg-[var(--bg-surface)] px-2.5 py-1.5 text-xs text-[#35D6C0]">
                            Note: {task.notes}
                          </p>
                        )}
                      </div>

                      <div className="flex flex-wrap items-center gap-1.5 shrink-0">
                        <button
                          onClick={() => handleTaskStatus(task.id, "in_progress")}
                          title="Start / In Progress"
                          className="inline-flex items-center gap-1 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-2.5 py-1.5 text-xs hover:border-[#7865F5]"
                        >
                          <Play className="h-3 w-3 text-[#7865F5]" />
                          <span>Start</span>
                        </button>
                        <button
                          onClick={() => handleTaskStatus(task.id, "completed")}
                          title="Mark Complete"
                          className="inline-flex items-center gap-1 rounded-lg border border-[#35D6C0]/40 bg-[#35D6C0]/15 px-2.5 py-1.5 text-xs font-medium text-[#35D6C0]"
                        >
                          <CheckCircle2 className="h-3 w-3" />
                          <span>Complete</span>
                        </button>
                        <button
                          onClick={() => handleTaskStatus(task.id, "needs_revision")}
                          title="Request Revision"
                          className="inline-flex items-center gap-1 rounded-lg border border-[#FFB86B]/40 bg-[#FFB86B]/10 px-2.5 py-1.5 text-xs text-[#FFB86B]"
                        >
                          <RotateCcw className="h-3 w-3" />
                          <span>Revise</span>
                        </button>
                        <button
                          onClick={() => {
                            setEditingNoteId(editingNoteId === task.id ? null : task.id);
                            setNoteDraft(task.notes || "");
                          }}
                          title="Personal Notes"
                          className="inline-flex items-center gap-1 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-2.5 py-1.5 text-xs"
                        >
                          <StickyNote className="h-3 w-3" />
                          <span>Note</span>
                        </button>
                      </div>
                    </div>

                    {editingNoteId === task.id && (
                      <div className="mt-3 flex gap-2">
                        <input
                          type="text"
                          value={noteDraft}
                          onChange={(e) => setNoteDraft(e.target.value)}
                          placeholder="Add personal takeaway, blocker, or revision note..."
                          className="input-field py-1.5 text-xs"
                        />
                        <button onClick={() => handleSaveNote(task.id)} className="btn-primary px-3 py-1.5 text-xs">
                          Save
                        </button>
                      </div>
                    )}
                  </div>
                );
              })
            )}
          </div>
        </section>

        {/* Right Column: Schedule, Deadlines, Continue Learning */}
        <div className="space-y-6 xl:col-span-4">
          <section className="aurora-card p-5">
            <div className="mb-3 flex items-center justify-between">
              <h3 className="font-display text-base font-bold">Continue Learning</h3>
              <Link to="/app/learning-hub" className="text-xs text-[#7865F5] hover:underline">
                View all
              </Link>
            </div>
            <div className="space-y-2.5">
              {(overview?.continue_learning || []).map((item) => (
                <Link
                  key={item.slug}
                  to={`/app/topic/${item.slug}`}
                  className="flex items-center justify-between rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3 hover:border-[#7865F5]/50"
                >
                  <div>
                    <div className="text-xs font-semibold">{item.title}</div>
                    <div className="mt-0.5 font-mono text-[11px] text-[var(--text-secondary)]">
                      {item.difficulty} · {item.completion_percent}%
                    </div>
                  </div>
                  <ArrowRight className="h-4 w-4 text-[#35D6C0]" />
                </Link>
              ))}
            </div>
          </section>

          <section className="aurora-card p-5">
            <div className="mb-3 flex items-center justify-between">
              <h3 className="font-display text-base font-bold">Today&apos;s Schedule</h3>
              <Link to="/app/calendar" className="text-xs text-[#7865F5] hover:underline">
                Calendar
              </Link>
            </div>
            <div className="space-y-2.5">
              {(overview?.today_schedule || []).length === 0 ? (
                <p className="text-xs text-[var(--text-secondary)]">No upcoming schedule blocks.</p>
              ) : (
                overview?.today_schedule.map((ev) => (
                  <div key={ev.id} className="flex items-start gap-2.5 rounded-xl bg-[var(--bg-elevated)] p-3 text-xs">
                    <CalendarClock className="mt-0.5 h-4 w-4 shrink-0 text-[#7865F5]" />
                    <div>
                      <div className="font-semibold">{ev.title}</div>
                      <div className="font-mono text-[11px] text-[var(--text-secondary)]">
                        {ev.date} · {ev.start_time}–{ev.end_time}
                      </div>
                    </div>
                  </div>
                ))
              )}
            </div>
          </section>

          <section className="aurora-card p-5">
            <div className="mb-3 flex items-center justify-between">
              <h3 className="font-display text-base font-bold">Upcoming Deadlines</h3>
              <Link to="/app/assignments" className="text-xs text-[#7865F5] hover:underline">
                Assignments
              </Link>
            </div>
            <div className="space-y-2.5">
              {(overview?.upcoming_deadlines || []).length === 0 ? (
                <p className="text-xs text-[var(--text-secondary)]">No pending assignment deadlines.</p>
              ) : (
                overview?.upcoming_deadlines.map((d) => (
                  <div key={d.id} className="flex items-center justify-between rounded-xl bg-[var(--bg-elevated)] p-3 text-xs">
                    <div className="flex items-center gap-2">
                      <AlertCircle className="h-4 w-4 text-[#FFB86B]" />
                      <div>
                        <div className="font-semibold">{d.title}</div>
                        <div className="text-[11px] text-[var(--text-secondary)]">{d.subject}</div>
                      </div>
                    </div>
                    <span className="font-mono text-[11px] text-[#FFB86B]">{d.due_date}</span>
                  </div>
                ))
              )}
            </div>
          </section>
        </div>
      </div>

      {/* Bottom Row: Weekly Performance Chart + Recent Activity */}
      <div className="grid gap-6 lg:grid-cols-12">
        <section className="aurora-card p-6 lg:col-span-7">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h3 className="font-display text-lg font-bold">Weekly Performance (Logged Hours)</h3>
              <p className="text-xs text-[var(--text-secondary)]">Computed directly from your completed tasks &amp; study sessions.</p>
            </div>
            <span className="font-mono text-xs text-[#35D6C0]">{s?.total_study_hours ?? 0} hrs logged</span>
          </div>
          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={overview?.daily_study_hours || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.12)" />
                <XAxis dataKey="date" stroke="#A7B2C5" fontSize={11} />
                <YAxis stroke="#A7B2C5" fontSize={11} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#18243A",
                    borderColor: "rgba(255,255,255,0.1)",
                    borderRadius: "12px",
                    color: "#F8FAFC",
                  }}
                />
                <Bar dataKey="hours" fill="#7865F5" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="aurora-card p-6 lg:col-span-5">
          <h3 className="mb-4 font-display text-lg font-bold">Recent Activity</h3>
          <div className="space-y-2.5">
            {(overview?.recent_activity || []).length === 0 ? (
              <p className="text-xs text-[var(--text-secondary)]">Complete or start a task to record activity.</p>
            ) : (
              overview?.recent_activity.map((act) => (
                <div key={act.id} className="flex items-center justify-between rounded-xl bg-[var(--bg-elevated)] p-3 text-xs">
                  <div className="flex items-center gap-2.5">
                    <Clock className="h-4 w-4 text-[#35D6C0]" />
                    <div>
                      <div className="font-medium">{act.title}</div>
                      <div className="text-[11px] text-[var(--text-secondary)]">
                        {act.subject} · {act.date}
                      </div>
                    </div>
                  </div>
                  <span className="font-mono text-[10px] uppercase text-[#35D6C0]">{act.status.replace("_", " ")}</span>
                </div>
              ))
            )}
          </div>
        </section>
      </div>
    </div>
  );
}
