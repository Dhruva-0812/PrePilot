import React, { useCallback, useEffect, useState } from "react";
import { Loader2, PlusCircle } from "lucide-react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "../lib/api";

interface AnalyticsData {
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
  weekly_consistency: { week: string; active_days: number; hours: number }[];
  monthly_progress: { track: string; progress: number }[];
  gate_mock_performance: { title: string; subject: string; score: number; accuracy: number; date: string }[];
  dsa_by_difficulty: { difficulty: string; count: number }[];
  python_vs_c: { metric: string; Python: number; C: number }[];
  projects_completion: { category: string; completed: number; total: number; avg_completion: number }[];
  subject_performance: { subject: string; completion: number; hours: number }[];
}

const PIE_COLORS = ["#35D6C0", "#7865F5", "#FFB86B"];

export default function AnalyticsPage() {
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [days, setDays] = useState(30);
  const [subjectFilter, setSubjectFilter] = useState("All");
  const [loading, setLoading] = useState(true);

  // Real session & mock loggers
  const [sessSubject, setSessSubject] = useState("DSA");
  const [sessMinutes, setSessMinutes] = useState(45);
  const [sessProblems, setSessProblems] = useState(2);
  const [mockTitle, setMockTitle] = useState("");
  const [mockScore, setMockScore] = useState(64);
  const [mockAcc, setMockAcc] = useState(78);

  const load = useCallback(() => {
    setLoading(true);
    api
      .get<AnalyticsData>(`/api/analytics/overview?days=${days}&subject=${encodeURIComponent(subjectFilter)}`)
      .then(setData)
      .finally(() => setLoading(false));
  }, [days, subjectFilter]);

  useEffect(() => {
    load();
  }, [load]);

  const handleLogSession = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post("/api/analytics/sessions", {
      subject: sessSubject,
      duration_minutes: sessMinutes,
      problems_solved: sessProblems,
      difficulty_medium: sessProblems,
    });
    load();
  };

  const handleLogMock = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!mockTitle.trim()) return;
    await api.post("/api/analytics/gate-mocks", {
      title: mockTitle,
      subject: "GATE CS",
      score: mockScore,
      accuracy: mockAcc,
    });
    setMockTitle("");
    load();
  };

  if (loading || !data) {
    return (
      <div className="flex h-64 items-center justify-center">
        <Loader2 className="h-7 w-7 animate-spin text-[#7865F5]" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <h1 className="font-display text-2xl font-bold sm:text-3xl">Learning Analytics</h1>
          <p className="mt-1 text-sm text-[var(--text-secondary)]">
            Live metrics aggregated directly from your database sessions, completed topics, mocks, and projects.
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          <select value={days} onChange={(e) => setDays(Number(e.target.value))} className="input-field w-auto py-1.5 text-xs">
            <option value={7}>Last 7 Days</option>
            <option value={30}>Last 30 Days</option>
            <option value={90}>Last 90 Days</option>
          </select>
          <select
            value={subjectFilter}
            onChange={(e) => setSubjectFilter(e.target.value)}
            className="input-field w-auto py-1.5 text-xs"
          >
            <option value="All">All Subjects</option>
            <option value="Python">Python</option>
            <option value="C">C</option>
            <option value="DSA">DSA</option>
            <option value="GATE">GATE</option>
            <option value="AI/ML">AI/ML</option>
          </select>
        </div>
      </div>

      {/* Real Activity Loggers */}
      <div className="grid gap-4 lg:grid-cols-2">
        <form onSubmit={handleLogSession} className="aurora-card flex flex-wrap items-end gap-3 p-4">
          <div className="min-w-[110px] flex-1">
            <label className="mb-1 block text-[11px] text-[var(--text-secondary)]">Log Study Session</label>
            <select value={sessSubject} onChange={(e) => setSessSubject(e.target.value)} className="input-field py-1.5 text-xs">
              <option>DSA</option>
              <option>GATE</option>
              <option>Python</option>
              <option>C</option>
              <option>AI/ML</option>
            </select>
          </div>
          <div className="w-24">
            <label className="mb-1 block text-[11px] text-[var(--text-secondary)]">Minutes</label>
            <input
              type="number"
              min={5}
              max={600}
              value={sessMinutes}
              onChange={(e) => setSessMinutes(Number(e.target.value))}
              className="input-field py-1.5 text-xs"
            />
          </div>
          <div className="w-24">
            <label className="mb-1 block text-[11px] text-[var(--text-secondary)]">Problems</label>
            <input
              type="number"
              min={0}
              max={50}
              value={sessProblems}
              onChange={(e) => setSessProblems(Number(e.target.value))}
              className="input-field py-1.5 text-xs"
            />
          </div>
          <button type="submit" className="btn-primary inline-flex items-center gap-1.5 px-3.5 py-2 text-xs">
            <PlusCircle className="h-3.5 w-3.5" /> Log Session
          </button>
        </form>

        <form onSubmit={handleLogMock} className="aurora-card flex flex-wrap items-end gap-3 p-4">
          <div className="min-w-[140px] flex-1">
            <label className="mb-1 block text-[11px] text-[var(--text-secondary)]">Record GATE Mock Score</label>
            <input
              type="text"
              value={mockTitle}
              onChange={(e) => setMockTitle(e.target.value)}
              placeholder="e.g., GATE CS Mock #2"
              className="input-field py-1.5 text-xs"
            />
          </div>
          <div className="w-20">
            <label className="mb-1 block text-[11px] text-[var(--text-secondary)]">Score</label>
            <input
              type="number"
              min={0}
              max={100}
              value={mockScore}
              onChange={(e) => setMockScore(Number(e.target.value))}
              className="input-field py-1.5 text-xs"
            />
          </div>
          <div className="w-20">
            <label className="mb-1 block text-[11px] text-[var(--text-secondary)]">Acc %</label>
            <input
              type="number"
              min={0}
              max={100}
              value={mockAcc}
              onChange={(e) => setMockAcc(Number(e.target.value))}
              className="input-field py-1.5 text-xs"
            />
          </div>
          <button type="submit" className="btn-primary inline-flex items-center gap-1.5 px-3.5 py-2 text-xs">
            <PlusCircle className="h-3.5 w-3.5" /> Record Mock
          </button>
        </form>
      </div>

      {/* 8 Charts Grid */}
      <div className="grid gap-6 lg:grid-cols-2">
        {/* 1. Daily Study Hours */}
        <section className="aurora-card p-5">
          <h3 className="font-display text-base font-bold">1. Daily Study Hours</h3>
          <div className="mt-4 h-56">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data.daily_study_hours}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.12)" />
                <XAxis dataKey="date" stroke="#A7B2C5" fontSize={11} />
                <YAxis stroke="#A7B2C5" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: "#18243A", borderRadius: 12, border: "none" }} />
                <Area type="monotone" dataKey="hours" stroke="#7865F5" fill="#7865F5" fillOpacity={0.25} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </section>

        {/* 2. Weekly Consistency */}
        <section className="aurora-card p-5">
          <h3 className="font-display text-base font-bold">2. Weekly Consistency (Active Days)</h3>
          <div className="mt-4 h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.weekly_consistency}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.12)" />
                <XAxis dataKey="week" stroke="#A7B2C5" fontSize={11} />
                <YAxis stroke="#A7B2C5" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: "#18243A", borderRadius: 12, border: "none" }} />
                <Bar dataKey="active_days" fill="#35D6C0" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        {/* 3. Monthly Progress Across Tracks */}
        <section className="aurora-card p-5">
          <h3 className="font-display text-base font-bold">3. Track Completion Progress (%)</h3>
          <div className="mt-4 h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.monthly_progress}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.12)" />
                <XAxis dataKey="track" stroke="#A7B2C5" fontSize={11} />
                <YAxis domain={[0, 100]} stroke="#A7B2C5" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: "#18243A", borderRadius: 12, border: "none" }} />
                <Bar dataKey="progress" fill="#7865F5" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        {/* 4. GATE Mock Performance */}
        <section className="aurora-card p-5">
          <h3 className="font-display text-base font-bold">4. GATE Mock Performance</h3>
          {data.gate_mock_performance.length === 0 ? (
            <div className="flex h-56 items-center justify-center text-xs text-[var(--text-secondary)]">
              No GATE mock attempts recorded yet. Use the form above after taking a mock test.
            </div>
          ) : (
            <div className="mt-4 h-56">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data.gate_mock_performance}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.12)" />
                  <XAxis dataKey="title" stroke="#A7B2C5" fontSize={11} />
                  <YAxis domain={[0, 100]} stroke="#A7B2C5" fontSize={11} />
                  <Tooltip contentStyle={{ backgroundColor: "#18243A", borderRadius: 12, border: "none" }} />
                  <Legend />
                  <Line type="monotone" dataKey="score" stroke="#FFB86B" strokeWidth={2} />
                  <Line type="monotone" dataKey="accuracy" stroke="#35D6C0" strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}
        </section>

        {/* 5. DSA Problems by Difficulty */}
        <section className="aurora-card p-5">
          <h3 className="font-display text-base font-bold">5. DSA Problems by Difficulty</h3>
          {data.dsa_by_difficulty.every((d) => d.count === 0) ? (
            <div className="flex h-56 items-center justify-center text-xs text-[var(--text-secondary)]">
              Complete DSA topics or log practice sessions to view difficulty distribution.
            </div>
          ) : (
            <div className="mt-4 h-56">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={data.dsa_by_difficulty} dataKey="count" nameKey="difficulty" cx="50%" cy="50%" outerRadius={78} label>
                    {data.dsa_by_difficulty.map((_, idx) => (
                      <Cell key={idx} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip contentStyle={{ backgroundColor: "#18243A", borderRadius: 12, border: "none" }} />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>
          )}
        </section>

        {/* 6. Python vs C Progress */}
        <section className="aurora-card p-5">
          <h3 className="font-display text-base font-bold">6. Python vs C Progress</h3>
          <div className="mt-4 h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.python_vs_c}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.12)" />
                <XAxis dataKey="metric" stroke="#A7B2C5" fontSize={11} />
                <YAxis stroke="#A7B2C5" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: "#18243A", borderRadius: 12, border: "none" }} />
                <Legend />
                <Bar dataKey="Python" fill="#35D6C0" radius={[6, 6, 0, 0]} />
                <Bar dataKey="C" fill="#FFB86B" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        {/* 7. AI/ML & Project Completion */}
        <section className="aurora-card p-5">
          <h3 className="font-display text-base font-bold">7. Project &amp; AI/ML Completion (%)</h3>
          <div className="mt-4 h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.projects_completion}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.12)" />
                <XAxis dataKey="category" stroke="#A7B2C5" fontSize={11} />
                <YAxis domain={[0, 100]} stroke="#A7B2C5" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: "#18243A", borderRadius: 12, border: "none" }} />
                <Bar dataKey="avg_completion" name="Avg Completion %" fill="#35D6C0" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        {/* 8. Subject-wise Performance */}
        <section className="aurora-card p-5">
          <h3 className="font-display text-base font-bold">8. Subject-Wise Performance (Hours &amp; %)</h3>
          <div className="mt-4 h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.subject_performance}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.12)" />
                <XAxis dataKey="subject" stroke="#A7B2C5" fontSize={11} />
                <YAxis stroke="#A7B2C5" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: "#18243A", borderRadius: 12, border: "none" }} />
                <Legend />
                <Bar dataKey="completion" name="Completion %" fill="#7865F5" radius={[6, 6, 0, 0]} />
                <Bar dataKey="hours" name="Hours Logged" fill="#FFB86B" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>
    </div>
  );
}
