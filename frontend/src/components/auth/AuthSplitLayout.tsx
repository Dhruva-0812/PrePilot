import React from "react";
import { Link } from "react-router-dom";
import { CheckCircle2, Moon, Sparkles, Sun } from "lucide-react";
import { useTheme } from "../../context/ThemeContext";

export default function AuthSplitLayout({
  title,
  subtitle,
  children,
}: {
  title: string;
  subtitle: string;
  children: React.ReactNode;
}) {
  const { theme, toggleTheme } = useTheme();

  return (
    <div className="min-h-screen grid lg:grid-cols-12 aurora-grid-bg">
      {/* Left Split: Brand & Visual Illustration */}
      <div className="relative hidden flex-col justify-between overflow-hidden bg-[#18243A] p-10 text-white lg:col-span-5 lg:flex">
        <div className="pointer-events-none absolute -left-20 -top-20 h-72 w-72 rounded-full bg-[#7865F5]/30 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-24 -right-20 h-80 w-80 rounded-full bg-[#35D6C0]/20 blur-3xl" />

        <div className="relative z-10 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-[#7865F5] to-[#35D6C0] text-white shadow-glow">
              <Sparkles className="h-5 w-5" />
            </div>
            <span className="font-display text-xl font-bold tracking-tight">PrepPilot</span>
          </Link>
        </div>

        <div className="relative z-10 space-y-6">
          <div className="rounded-2xl border border-white/10 bg-[#101827]/80 p-6 backdrop-blur-md">
            <div className="mb-3 flex items-center justify-between text-xs font-mono text-[#35D6C0]">
              <span>DAILY AI MISSION</span>
              <span>GATE + PLACEMENTS</span>
            </div>
            <div className="space-y-3">
              {[
                { label: "DSA: Prefix Sums & Sliding Window", badge: "O(n)", color: "#7865F5" },
                { label: "GATE CS: Virtual Memory & TLB EAT", badge: "PYQ", color: "#FFB86B" },
                { label: "GridSense: Lag Feature Pipeline", badge: "AI/ML", color: "#35D6C0" },
              ].map((item) => (
                <div
                  key={item.label}
                  className="flex items-center justify-between rounded-xl border border-white/5 bg-white/5 px-3.5 py-2.5 text-xs"
                >
                  <div className="flex items-center gap-2.5">
                    <CheckCircle2 className="h-4 w-4 text-[#35D6C0]" />
                    <span>{item.label}</span>
                  </div>
                  <span
                    className="rounded-md px-2 py-0.5 font-mono text-[10px]"
                    style={{ backgroundColor: `${item.color}25`, color: item.color }}
                  >
                    {item.badge}
                  </span>
                </div>
              ))}
            </div>
          </div>

          <div>
            <h2 className="font-display text-2xl font-bold leading-snug">
              Structured engineering prep without scattered spreadsheets.
            </h2>
            <p className="mt-2 text-sm text-[#A7B2C5]">
              Master Python & C side-by-side, solve GATE CS PYQs, ship 38 projects, and track real study analytics.
            </p>
          </div>
        </div>

        <div className="relative z-10 flex items-center justify-between text-xs text-[#A7B2C5]">
          <span>Midnight Aurora Learning OS</span>
          <span className="font-mono">v1.0</span>
        </div>
      </div>

      {/* Right Split: Form */}
      <div className="flex flex-col justify-between p-6 sm:p-10 lg:col-span-7">
        <div className="flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2 lg:hidden">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-[#7865F5] to-[#35D6C0] text-white">
              <Sparkles className="h-4 w-4" />
            </div>
            <span className="font-display font-bold">PrepPilot</span>
          </Link>
          <div className="ml-auto flex items-center gap-3">
            <button
              type="button"
              onClick={toggleTheme}
              aria-label="Toggle theme"
              className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-2 text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
            >
              {theme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
          </div>
        </div>

        <div className="mx-auto my-auto w-full max-w-md py-8">
          <h1 className="font-display text-3xl font-bold tracking-tight">{title}</h1>
          <p className="mt-2 text-sm text-[var(--text-secondary)]">{subtitle}</p>
          <div className="mt-7">{children}</div>
        </div>

        <div className="text-center text-xs text-[var(--text-secondary)]">
          Protected with bcrypt password hashing &amp; signed JWT authentication.
        </div>
      </div>
    </div>
  );
}
