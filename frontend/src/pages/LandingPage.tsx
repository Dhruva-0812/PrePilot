import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import {
  ArrowRight,
  BarChart3,
  BookOpen,
  BrainCircuit,
  CheckCircle2,
  Code2,
  Cpu,
  FolderGit2,
  GraduationCap,
  Layers,
  Moon,
  Sparkles,
  Sun,
  Terminal,
  Video,
  Zap,
} from "lucide-react";
import Hero3DScene from "../components/landing/Hero3DScene";
import { useTheme } from "../context/ThemeContext";
import { useAuth } from "../context/AuthContext";

function AnimatedCounter({ target, suffix = "" }: { target: number; suffix?: string }) {
  const [val, setVal] = useState(0);
  useEffect(() => {
    let start = 0;
    const step = Math.max(1, Math.ceil(target / 28));
    const id = setInterval(() => {
      start += step;
      if (start >= target) {
        setVal(target);
        clearInterval(id);
      } else {
        setVal(start);
      }
    }, 28);
    return () => clearInterval(id);
  }, [target]);
  return (
    <span>
      {val}
      {suffix}
    </span>
  );
}

const fadeUp = {
  hidden: { opacity: 0, y: 24 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.55, ease: "easeOut" } },
};

export default function LandingPage() {
  const { theme, toggleTheme } = useTheme();
  const { user } = useAuth();
  const [codeTab, setCodeTab] = useState<"python" | "c">("python");

  return (
    <div className="min-h-screen aurora-grid-bg">
      {/* Top Navbar */}
      <header className="sticky top-0 z-40 border-b border-[var(--border-subtle)] bg-[var(--bg-main)]/85 backdrop-blur-md">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3.5 sm:px-6 lg:px-8">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-[#7865F5] to-[#35D6C0] text-white shadow-glow">
              <Sparkles className="h-5 w-5" />
            </div>
            <span className="font-display text-xl font-bold tracking-tight">PrepPilot</span>
          </Link>

          <nav className="hidden items-center gap-7 text-sm font-medium text-[var(--text-secondary)] md:flex">
            <a href="#how-it-works" className="hover:text-[var(--text-primary)] transition-colors">How it Works</a>
            <a href="#ecosystem" className="hover:text-[var(--text-primary)] transition-colors">Ecosystem</a>
            <a href="#gate-prep" className="hover:text-[var(--text-primary)] transition-colors">GATE CS</a>
            <a href="#projects-preview" className="hover:text-[var(--text-primary)] transition-colors">Projects</a>
            <a href="#analytics-preview" className="hover:text-[var(--text-primary)] transition-colors">Analytics</a>
          </nav>

          <div className="flex items-center gap-3">
            <button
              onClick={toggleTheme}
              aria-label="Toggle theme"
              className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-2 text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
            >
              {theme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
            {user ? (
              <Link to="/app/dashboard" className="btn-primary px-4 py-2 text-sm">
                Open Workspace
              </Link>
            ) : (
              <>
                <Link
                  to="/login"
                  className="hidden rounded-xl border border-[var(--border-subtle)] px-4 py-2 text-sm font-medium hover:bg-[var(--bg-surface)] sm:inline-block"
                >
                  Log in
                </Link>
                <Link to="/register" className="btn-primary px-4 py-2 text-sm">
                  Start Learning
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      <main>
        {/* 1. HERO SECTION */}
        <section className="relative overflow-hidden pb-16 pt-12 sm:pt-16 lg:pb-24">
          <div className="mx-auto grid max-w-7xl items-center gap-10 px-4 sm:px-6 lg:grid-cols-12 lg:px-8">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6 }}
              className="lg:col-span-6"
            >
              <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-[#7865F5]/30 bg-[#7865F5]/10 px-3.5 py-1.5 text-xs font-medium text-[#7865F5] dark:text-[#b7adff]">
                <Zap className="h-3.5 w-3.5 text-[#35D6C0]" />
                <span>Midnight Aurora Edition · GATE 2027 · Placements · AI/ML</span>
              </div>
              <h1 className="font-display text-4xl font-bold leading-[1.1] tracking-tight sm:text-5xl lg:text-6xl">
                Don&apos;t just learn.{" "}
                <span className="bg-gradient-to-r from-[#7865F5] via-[#35D6C0] to-[#FFB86B] bg-clip-text text-transparent">
                  Build your future.
                </span>
              </h1>
              <p className="mt-5 max-w-xl text-base leading-relaxed text-[var(--text-secondary)] sm:text-lg">
                One platform to master programming, crack GATE, prepare for placements and build real-world AI projects.
              </p>

              <div className="mt-8 flex flex-wrap items-center gap-4">
                <Link
                  to={user ? "/app/dashboard" : "/register"}
                  className="btn-primary inline-flex items-center gap-2 px-6 py-3.5 text-sm sm:text-base"
                >
                  <span>Start Learning</span>
                  <ArrowRight className="h-4 w-4" />
                </Link>
                <a
                  href="#how-it-works"
                  className="inline-flex items-center gap-2 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-6 py-3.5 text-sm font-semibold hover:border-[#7865F5]/50 sm:text-base"
                >
                  Explore Features
                </a>
              </div>

              {/* Structured Metrics Strip (Inspired by clean SaaS/Wix Tutor hierarchy) */}
              <div className="mt-10 grid grid-cols-3 gap-4 border-t border-[var(--border-subtle)] pt-6">
                <div>
                  <div className="font-display text-2xl font-bold text-[#35D6C0]">
                    <AnimatedCounter target={55} suffix="+" />
                  </div>
                  <p className="text-xs text-[var(--text-secondary)]">Structured Studio Lessons</p>
                </div>
                <div>
                  <div className="font-display text-2xl font-bold text-[#7865F5]">
                    <AnimatedCounter target={38} />
                  </div>
                  <p className="text-xs text-[var(--text-secondary)]">Major & Mini Projects</p>
                </div>
                <div>
                  <div className="font-display text-2xl font-bold text-[#FFB86B]">
                    <AnimatedCounter target={3} suffix="x" />
                  </div>
                  <p className="text-xs text-[var(--text-secondary)]">Gemini Video Prompts / Topic</p>
                </div>
              </div>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, scale: 0.96 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.7 }}
              className="lg:col-span-6"
            >
              <Hero3DScene />
            </motion.div>
          </div>
        </section>

        {/* 2. HOW PREPPILOT WORKS */}
        <section id="how-it-works" className="border-t border-[var(--border-subtle)] py-16 lg:py-24">
          <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
            <motion.div variants={fadeUp} initial="hidden" whileInView="visible" viewport={{ once: true }} className="max-w-2xl">
              <p className="font-mono text-xs uppercase tracking-widest text-[#35D6C0]">01 · Structured Workflow</p>
              <h2 className="mt-2 font-display text-3xl font-bold sm:text-4xl">How PrepPilot Works</h2>
              <p className="mt-3 text-[var(--text-secondary)]">
                Inspired by structured academic mentorship and modern developer tooling—every day is calibrated to your actual pace.
              </p>
            </motion.div>

            <div className="mt-10 grid gap-6 md:grid-cols-3">
              {[
                {
                  step: "01",
                  title: "Calibrate Your Roadmap",
                  desc: "Share your language background, DSA comfort, GATE 2027 timeline, and daily study hours during guided onboarding.",
                  icon: Layers,
                  color: "#7865F5",
                },
                {
                  step: "02",
                  title: "Execute Daily AI Missions",
                  desc: "The Daily AI Learning Engine inspects prior completion, schedules Python/C/DSA/GATE/AI tasks, and never auto-fakes progress.",
                  icon: BrainCircuit,
                  color: "#35D6C0",
                },
                {
                  step: "03",
                  title: "Master Concepts & Ship Projects",
                  desc: "Study in the 15-section Topic Studio with Python vs C labs, Gemini video prompts, 38 guided projects, and real analytics.",
                  icon: FolderGit2,
                  color: "#FFB86B",
                },
              ].map((item) => (
                <motion.div
                  key={item.step}
                  variants={fadeUp}
                  initial="hidden"
                  whileInView="visible"
                  viewport={{ once: true }}
                  className="aurora-card p-6 transition-transform duration-200 hover:-translate-y-1"
                >
                  <div className="mb-4 flex items-center justify-between">
                    <div
                      className="flex h-11 w-11 items-center justify-center rounded-xl"
                      style={{ backgroundColor: `${item.color}20`, color: item.color }}
                    >
                      <item.icon className="h-5 w-5" />
                    </div>
                    <span className="font-mono text-xs text-[var(--text-secondary)]">STEP {item.step}</span>
                  </div>
                  <h3 className="font-display text-xl font-semibold">{item.title}</h3>
                  <p className="mt-2 text-sm leading-relaxed text-[var(--text-secondary)]">{item.desc}</p>
                </motion.div>
              ))}
            </div>
          </div>
        </section>

        {/* 3. LEARNING ECOSYSTEM */}
        <section id="ecosystem" className="border-t border-[var(--border-subtle)] bg-[var(--bg-surface)]/40 py-16 lg:py-24">
          <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
            <motion.div variants={fadeUp} initial="hidden" whileInView="visible" viewport={{ once: true }} className="text-center">
              <p className="font-mono text-xs uppercase tracking-widest text-[#7865F5]">02 · Five Core Tracks</p>
              <h2 className="mt-2 font-display text-3xl font-bold sm:text-4xl">One Unified Learning Ecosystem</h2>
              <p className="mx-auto mt-3 max-w-2xl text-[var(--text-secondary)]">
                Each track includes prerequisite mapping, difficulty tags, time estimates, interactive assessments, and hands-on code.
              </p>
            </motion.div>

            <div className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-5">
              {[
                { name: "Python", modules: "8 Modules", tag: "Fundamentals -> FastAPI", color: "#35D6C0" },
                { name: "C Systems", modules: "10 Modules", tag: "Pointers, DMA & Structs", color: "#FFB86B" },
                { name: "DSA", modules: "14 Modules", tag: "Arrays -> Graphs & DP", color: "#7865F5" },
                { name: "GATE CS 2027", modules: "11 Subjects", tag: "OS, DBMS, CN, TOC & Math", color: "#7865F5" },
                { name: "AI / ML Lab", modules: "12 Modules", tag: "NumPy -> Deep Learning", color: "#35D6C0" },
              ].map((track) => (
                <div key={track.name} className="aurora-card flex flex-col justify-between p-5">
                  <div>
                    <span
                      className="inline-block rounded-lg px-2.5 py-1 font-mono text-xs font-medium"
                      style={{ backgroundColor: `${track.color}20`, color: track.color }}
                    >
                      {track.modules}
                    </span>
                    <h3 className="mt-4 font-display text-lg font-bold">{track.name}</h3>
                    <p className="mt-1 text-xs text-[var(--text-secondary)]">{track.tag}</p>
                  </div>
                  <Link
                    to="/register"
                    className="mt-5 inline-flex items-center gap-1.5 text-xs font-semibold text-[#7865F5] hover:underline"
                  >
                    Explore track <ArrowRight className="h-3.5 w-3.5" />
                  </Link>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* 4. PROGRAMMING AND DSA LEARNING */}
        <section className="border-t border-[var(--border-subtle)] py-16 lg:py-24">
          <div className="mx-auto grid max-w-7xl items-center gap-10 px-4 sm:px-6 lg:grid-cols-12 lg:px-8">
            <div className="lg:col-span-5">
              <p className="font-mono text-xs uppercase tracking-widest text-[#35D6C0]">03 · Bilingual Mastery</p>
              <h2 className="mt-2 font-display text-3xl font-bold sm:text-4xl">
                Programming & DSA in Python and C Side-by-Side
              </h2>
              <p className="mt-4 text-[var(--text-secondary)]">
                Understand both high-level algorithmic clarity in Python and exact stack/heap memory mechanics in C. Every Topic Studio lesson includes side-by-side implementations, complexity analysis, and common pitfalls.
              </p>
              <ul className="mt-6 space-y-2.5 text-sm">
                {[
                  "14-stage DSA progression from Asymptotics to Segment Trees & DSU",
                  "Side-by-side Python vs C memory & execution comparisons",
                  "3 Gemini AI video script prompts generated per lesson",
                ].map((pt) => (
                  <li key={pt} className="flex items-center gap-2.5">
                    <CheckCircle2 className="h-4 w-4 shrink-0 text-[#35D6C0]" />
                    <span>{pt}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="aurora-card overflow-hidden lg:col-span-7">
              <div className="flex items-center justify-between border-b border-[var(--border-subtle)] px-4 py-3">
                <div className="flex items-center gap-2 font-mono text-xs text-[var(--text-secondary)]">
                  <Code2 className="h-4 w-4 text-[#7865F5]" />
                  <span>Kadane&apos;s Maximum Subarray</span>
                </div>
                <div className="flex gap-1.5 rounded-lg bg-[var(--bg-elevated)] p-1">
                  <button
                    onClick={() => setCodeTab("python")}
                    className={`rounded-md px-3 py-1 font-mono text-xs font-medium transition ${
                      codeTab === "python" ? "bg-[#7865F5] text-white" : "text-[var(--text-secondary)]"
                    }`}
                  >
                    Python
                  </button>
                  <button
                    onClick={() => setCodeTab("c")}
                    className={`rounded-md px-3 py-1 font-mono text-xs font-medium transition ${
                      codeTab === "c" ? "bg-[#FFB86B] text-slate-950" : "text-[var(--text-secondary)]"
                    }`}
                  >
                    C11
                  </button>
                </div>
              </div>
              <pre className="overflow-x-auto p-5 font-mono text-xs leading-relaxed sm:text-sm">
                {codeTab === "python"
                  ? `def max_subarray(nums: list[int]) -> int:
    best = cur = nums[0]
    for x in nums[1:]:
        cur = max(x, cur + x)
        best = max(best, cur)
    return best  # Time: O(n), Space: O(1)`
                  : `int max_subarray(const int a[], int n) {
    int best = a[0], cur = a[0];
    for (int i = 1; i < n; i++) {
        cur = (a[i] > cur + a[i]) ? a[i] : cur + a[i];
        if (cur > best) best = cur;
    }
    return best; // Native O(n) zero-alloc
}`}
              </pre>
            </div>
          </div>
        </section>

        {/* 5. GATE PREPARATION & 6. AI/ML LEARNING */}
        <section id="gate-prep" className="border-t border-[var(--border-subtle)] bg-[var(--bg-surface)]/40 py-16 lg:py-24">
          <div className="mx-auto grid max-w-7xl gap-8 px-4 sm:px-6 lg:grid-cols-2 lg:px-8">
            <div className="aurora-card p-7">
              <div className="flex items-center gap-3">
                <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-[#7865F5]/20 text-[#7865F5]">
                  <GraduationCap className="h-5 w-5" />
                </div>
                <div>
                  <p className="font-mono text-xs text-[#7865F5]">04 · GATE CS 2027</p>
                  <h3 className="font-display text-2xl font-bold">GATE Preparation Engine</h3>
                </div>
              </div>
              <p className="mt-4 text-sm leading-relaxed text-[var(--text-secondary)]">
                Cover all 11 GATE CS subjects—OS, COA, DBMS, CN, TOC, Compiler Design, Algorithms, Digital Logic, and Engineering Mathematics—with formula sheets, visual system diagrams, and previous year questions.
              </p>
              <div className="mt-5 flex flex-wrap gap-2">
                {["Operating Systems", "Computer Networks", "DBMS & B+ Trees", "TOC & Compilers", "Discrete Math"].map((s) => (
                  <span key={s} className="rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-1 text-xs">
                    {s}
                  </span>
                ))}
              </div>
            </div>

            <div className="aurora-card p-7">
              <div className="flex items-center gap-3">
                <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-[#35D6C0]/20 text-[#35D6C0]">
                  <Cpu className="h-5 w-5" />
                </div>
                <div>
                  <p className="font-mono text-xs text-[#35D6C0]">05 · AI / ML Lab</p>
                  <h3 className="font-display text-2xl font-bold">Applied AI/ML Engineering</h3>
                </div>
              </div>
              <p className="mt-4 text-sm leading-relaxed text-[var(--text-secondary)]">
                Bridge mathematical intuition and production ML: NumPy vectorization, Pandas time-series, leak-free Scikit-learn pipelines, deep learning, ROC-AUC calibration, and FastAPI model deployment.
              </p>
              <div className="mt-5 flex flex-wrap gap-2">
                {["NumPy & Pandas", "Linear Algebra & SVD", "XGBoost & Trees", "PyTorch & Transformers", "FastAPI Serving"].map((s) => (
                  <span key={s} className="rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-1 text-xs">
                    {s}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </section>

        {/* 7. PROJECT WORKSPACE & 8. DAILY AI TASK GENERATION */}
        <section id="projects-preview" className="border-t border-[var(--border-subtle)] py-16 lg:py-24">
          <div className="mx-auto grid max-w-7xl gap-8 px-4 sm:px-6 lg:grid-cols-2 lg:px-8">
            <div className="aurora-card p-7">
              <p className="font-mono text-xs uppercase tracking-widest text-[#FFB86B]">06 · Portfolio Workspace</p>
              <h3 className="mt-2 font-display text-2xl font-bold">2 Flagship Major Projects + 36 Mini-Projects</h3>
              <p className="mt-3 text-sm text-[var(--text-secondary)]">
                Manage milestones, bugs, implementation tasks, and GitHub links for <strong>PrepPilot</strong> and <strong>GridSense</strong> (AI Electricity Demand Forecasting & Anomaly Detection), alongside 12 Python, 12 C, and 12 AI/ML mini-projects.
              </p>
              <div className="mt-6 space-y-3">
                {[
                  { name: "Major: PrepPilot SaaS Platform", pct: 55, color: "#7865F5" },
                  { name: "Major: GridSense Smart-Grid AI", pct: 30, color: "#35D6C0" },
                  { name: "36 Mini-Projects (Python · C · AI/ML)", pct: 100, color: "#FFB86B", label: "36 blueprints ready" },
                ].map((p) => (
                  <div key={p.name} className="rounded-xl bg-[var(--bg-elevated)] p-3.5">
                    <div className="flex justify-between text-xs font-medium">
                      <span>{p.name}</span>
                      <span className="font-mono" style={{ color: p.color }}>{p.label ?? `${p.pct}%`}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="aurora-card p-7">
              <p className="font-mono text-xs uppercase tracking-widest text-[#7865F5]">07 · Daily AI Learning Engine</p>
              <h3 className="mt-2 font-display text-2xl font-bold">Adaptive Daily Missions & Video Prompts</h3>
              <p className="mt-3 text-sm text-[var(--text-secondary)]">
                Every morning, PrepPilot reads your roadmap, checks yesterday&apos;s actual completions, scales workload if you need revision, and generates Python, C, and AI/ML Gemini video prompts for your target topics.
              </p>
              <div className="mt-6 space-y-2.5 text-xs">
                {[
                  { icon: Terminal, text: "Covers GATE, Python, C, DSA, AI/ML, Projects & B.E. Honours", badge: "8 Pillars" },
                  { icon: Video, text: "Generates Python, C & AI/ML Gemini Video Prompts per lesson", badge: "Gemini API" },
                  { icon: BookOpen, text: "Never auto-marks incomplete tasks complete — manual review", badge: "Honest Tracking" },
                ].map((row) => (
                  <div key={row.text} className="flex items-center justify-between rounded-xl bg-[var(--bg-elevated)] p-3.5">
                    <div className="flex items-center gap-2.5">
                      <row.icon className="h-4 w-4 text-[#35D6C0]" />
                      <span>{row.text}</span>
                    </div>
                    <span className="rounded-md bg-[#7865F5]/15 px-2 py-0.5 font-mono text-[10px] text-[#7865F5] dark:text-[#b7adff]">
                      {row.badge}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>

        {/* 9. LEARNING ANALYTICS PREVIEW */}
        <section id="analytics-preview" className="border-t border-[var(--border-subtle)] bg-[var(--bg-surface)]/40 py-16 lg:py-24">
          <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
            <div className="aurora-card p-8">
              <div className="grid items-center gap-8 lg:grid-cols-12">
                <div className="lg:col-span-6">
                  <div className="inline-flex items-center gap-2 font-mono text-xs text-[#35D6C0]">
                    <BarChart3 className="h-4 w-4" />
                    <span>08 · Zero-Fake Analytics</span>
                  </div>
                  <h2 className="mt-2 font-display text-3xl font-bold">Real Metrics From Your Actual Effort</h2>
                  <p className="mt-3 text-sm leading-relaxed text-[var(--text-secondary)]">
                    Every chart in PrepPilot aggregates real backend database sessions—study hours, weekly consistency, GATE mock accuracy, DSA difficulty spread, and Python vs C balance.
                  </p>
                </div>
                <div className="grid grid-cols-2 gap-4 lg:col-span-6">
                  {[
                    { label: "Daily Study Hours", value: "Tracked per session", accent: "#7865F5" },
                    { label: "GATE Mock Accuracy", value: "Per-subject history", accent: "#35D6C0" },
                    { label: "Python vs C Balance", value: "Live curriculum delta", accent: "#FFB86B" },
                    { label: "AI/ML Deliverables", value: "GridSense + 12 labs", accent: "#35D6C0" },
                  ].map((m) => (
                    <div key={m.label} className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-4">
                      <div className="h-1.5 w-10 rounded-full" style={{ backgroundColor: m.accent }} />
                      <div className="mt-3 font-display text-sm font-semibold">{m.label}</div>
                      <div className="mt-1 text-xs text-[var(--text-secondary)]">{m.value}</div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* 10. TESTIMONIALS (CLEARLY MARKED SAMPLE CONTENT) */}
        <section className="border-t border-[var(--border-subtle)] py-16 lg:py-24">
          <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
            <div className="flex flex-col items-start justify-between gap-4 sm:flex-row sm:items-end">
              <div>
                <p className="font-mono text-xs uppercase tracking-widest text-[#FFB86B]">09 · Community Preview</p>
                <h2 className="mt-2 font-display text-3xl font-bold">Built for Ambitious Engineering Students</h2>
              </div>
              <span className="rounded-full border border-[#FFB86B]/40 bg-[#FFB86B]/10 px-3.5 py-1 font-mono text-xs text-[#FFB86B]">
                Sample Preview Testimonials (Illustrative Personas)
              </span>
            </div>

            <div className="mt-8 grid gap-6 md:grid-cols-3">
              {[
                {
                  name: "Sample Persona · B.E. CSE Final Year",
                  role: "GATE 2027 + Product Placement Track",
                  quote: "Having C pointer memory diagrams right beside Python solutions and GATE OS formulas cut my context-switching in half.",
                },
                {
                  name: "Sample Persona · AI/ML Honours Student",
                  role: "GridSense & 12 ML Mini-Projects",
                  quote: "The Topic Studio assessments and Gemini video prompts make revising complex concepts like SVD and backpropagation genuinely fast.",
                },
                {
                  name: "Sample Persona · Pre-Final Year Learner",
                  role: "DSA + Systems Foundations",
                  quote: "Because incomplete tasks never auto-complete, my streak and weekly consistency charts reflect what I actually mastered.",
                },
              ].map((t) => (
                <div key={t.name} className="aurora-card flex flex-col justify-between p-6">
                  <div>
                    <span className="inline-block rounded-md bg-[var(--bg-elevated)] px-2 py-0.5 font-mono text-[10px] text-[#FFB86B]">
                      SAMPLE CONTENT
                    </span>
                    <p className="mt-4 text-sm leading-relaxed text-[var(--text-secondary)]">&ldquo;{t.quote}&rdquo;</p>
                  </div>
                  <div className="mt-5 border-t border-[var(--border-subtle)] pt-4">
                    <div className="font-display text-sm font-semibold">{t.name}</div>
                    <div className="text-xs text-[var(--text-secondary)]">{t.role}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* 11. FINAL CALL-TO-ACTION */}
        <section className="border-t border-[var(--border-subtle)] py-16 lg:py-24">
          <div className="mx-auto max-w-4xl px-4 text-center sm:px-6">
            <div className="aurora-card relative overflow-hidden p-10 sm:p-14">
              <div className="pointer-events-none absolute -right-16 -top-16 h-52 w-52 rounded-full bg-[#7865F5]/20 blur-3xl" />
              <div className="pointer-events-none absolute -bottom-16 -left-16 h-52 w-52 rounded-full bg-[#35D6C0]/20 blur-3xl" />
              <h2 className="relative font-display text-3xl font-bold sm:text-4xl">
                Ready to Turn Daily Discipline into Measurable Mastery?
              </h2>
              <p className="relative mx-auto mt-4 max-w-xl text-sm text-[var(--text-secondary)] sm:text-base">
                Create your account, complete the 60-second onboarding calibration, and receive your first adaptive AI learning mission today.
              </p>
              <div className="relative mt-8 flex flex-wrap justify-center gap-4">
                <Link to="/register" className="btn-primary inline-flex items-center gap-2 px-7 py-3.5 text-base">
                  Create Free Account <ArrowRight className="h-4 w-4" />
                </Link>
                <Link
                  to="/login"
                  className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-7 py-3.5 text-base font-semibold hover:border-[#35D6C0]/50"
                >
                  Sign In
                </Link>
              </div>
            </div>
          </div>
        </section>
      </main>

      {/* 12. FOOTER */}
      <footer className="border-t border-[var(--border-subtle)] py-10">
        <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-4 px-4 text-sm text-[var(--text-secondary)] sm:flex-row sm:px-6 lg:px-8">
          <div className="flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-[#7865F5]" />
            <span className="font-display font-semibold text-[var(--text-primary)]">PrepPilot</span>
            <span>· AI-Powered Personal Learning Platform</span>
          </div>
          <div className="flex items-center gap-6">
            <Link to="/login" className="hover:text-[var(--text-primary)]">Login</Link>
            <Link to="/register" className="hover:text-[var(--text-primary)]">Register</Link>
            <a href="#ecosystem" className="hover:text-[var(--text-primary)]">Curriculum</a>
          </div>
        </div>
      </footer>
    </div>
  );
}
