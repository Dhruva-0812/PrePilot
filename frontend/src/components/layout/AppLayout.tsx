import React, { useEffect, useState } from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  BarChart3,
  Bell,
  BookOpen,
  BookOpenCheck,
  Calendar as CalendarIcon,
  ChevronLeft,
  ChevronRight,
  ClipboardList,
  Code2,
  Cpu,
  FileBarChart2,
  FolderGit2,
  GitBranch,
  GraduationCap,
  LayoutDashboard,
  LogOut,
  Menu,
  Moon,
  Search,
  Settings,
  ShieldCheck,
  Sparkles,
  Sun,
  Target,
  User as UserIcon,
  X,
  Zap,
} from "lucide-react";
import { useAuth } from "../../context/AuthContext";
import { useTheme } from "../../context/ThemeContext";
import { api } from "../../lib/api";
import type { NotificationItem } from "../../types";

const NAV_ITEMS = [
  { label: "Dashboard", to: "/app/dashboard", icon: LayoutDashboard },
  { label: "Daily Mission", to: "/app/daily-mission", icon: Zap },
  { label: "Lesson Viewer", to: "/app/lesson", icon: BookOpenCheck },
  { label: "Code Lab", to: "/app/code-lab", icon: ShieldCheck },
  { label: "Weekly DSA", to: "/app/weekly-dsa", icon: Target },
  { label: "Weekly Report", to: "/app/weekly-report", icon: FileBarChart2 },
  { label: "Learning Hub", to: "/app/learning-hub", icon: BookOpen },
  { label: "GATE 2027", to: "/app/gate-2027", icon: GraduationCap },
  { label: "Python + C", to: "/app/python-c", icon: Code2 },
  { label: "DSA", to: "/app/dsa", icon: GitBranch },
  { label: "AI/ML Lab", to: "/app/aiml-lab", icon: Cpu },
  { label: "Assignments", to: "/app/assignments", icon: ClipboardList },
  { label: "Projects", to: "/app/projects", icon: FolderGit2 },
  { label: "Analytics", to: "/app/analytics", icon: BarChart3 },
  { label: "Calendar", to: "/app/calendar", icon: CalendarIcon },
  { label: "Profile", to: "/app/profile", icon: UserIcon },
  { label: "Settings", to: "/app/settings", icon: Settings },
];

export default function AppLayout() {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();

  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  // Search
  const [searchQ, setSearchQ] = useState("");
  const [searchRes, setSearchRes] = useState<{
    topics: { slug: string; title: string; difficulty: string }[];
    projects: { slug: string; title: string; category: string }[];
    assignments: { id: number; title: string; subject: string }[];
  } | null>(null);

  // Notifications
  const [notifs, setNotifs] = useState<NotificationItem[]>([]);
  const [notifOpen, setNotifOpen] = useState(false);

  useEffect(() => {
    api.get<NotificationItem[]>("/api/notifications").then(setNotifs).catch(() => {});
  }, []);

  useEffect(() => {
    const trimmed = searchQ.trim();
    if (!trimmed) {
      setSearchRes(null);
      return;
    }
    const timer = setTimeout(() => {
      api
        .get<{
          topics: { slug: string; title: string; difficulty: string }[];
          projects: { slug: string; title: string; category: string }[];
          assignments: { id: number; title: string; subject: string }[];
        }>(`/api/learning/search?q=${encodeURIComponent(trimmed)}`)
        .then(setSearchRes)
        .catch(() => {});
    }, 220);
    return () => clearTimeout(timer);
  }, [searchQ]);

  const unreadCount = notifs.filter((n) => !n.is_read).length;

  const markAllRead = async () => {
    await api.post("/api/notifications/read-all");
    setNotifs((prev) => prev.map((n) => ({ ...n, is_read: true })));
  };

  const todayLabel = new Date().toLocaleDateString("en-US", {
    weekday: "short",
    month: "short",
    day: "numeric",
    year: "numeric",
  });

  const initials = (user?.full_name || "PP")
    .split(" ")
    .map((p) => p[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();

  return (
    <div className="flex min-h-screen bg-[var(--bg-main)] text-[var(--text-primary)]">
      {/* Mobile Overlay */}
      {mobileOpen && (
        <div
          onClick={() => setMobileOpen(false)}
          className="fixed inset-0 z-40 bg-black/55 backdrop-blur-sm lg:hidden"
        />
      )}

      {/* Left Collapsible Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-50 flex flex-col border-r border-[var(--border-subtle)] bg-[var(--bg-surface)] transition-all duration-200 lg:static ${
          collapsed ? "lg:w-20" : "lg:w-64"
        } ${mobileOpen ? "translate-x-0 w-64" : "-translate-x-full lg:translate-x-0"}`}
      >
        <div className="flex h-16 items-center justify-between border-b border-[var(--border-subtle)] px-4">
          <Link to="/app/dashboard" className="flex items-center gap-2.5 overflow-hidden">
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-[#7865F5] to-[#35D6C0] text-white shadow-glow">
              <Sparkles className="h-5 w-5" />
            </div>
            {!collapsed && <span className="font-display text-lg font-bold tracking-tight">PrepPilot</span>}
          </Link>
          <button
            onClick={() => setCollapsed((c) => !c)}
            aria-label="Collapse sidebar"
            className="hidden rounded-lg p-1.5 text-[var(--text-secondary)] hover:bg-[var(--bg-elevated)] lg:inline-flex"
          >
            {collapsed ? <ChevronRight className="h-4 w-4" /> : <ChevronLeft className="h-4 w-4" />}
          </button>
          <button
            onClick={() => setMobileOpen(false)}
            aria-label="Close navigation"
            className="rounded-lg p-1.5 text-[var(--text-secondary)] lg:hidden"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
          {NAV_ITEMS.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              onClick={() => setMobileOpen(false)}
              title={collapsed ? item.label : undefined}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors ${
                  isActive
                    ? "bg-[#7865F5]/15 text-[#7865F5] dark:text-white border border-[#7865F5]/30"
                    : "text-[var(--text-secondary)] hover:bg-[var(--bg-elevated)] hover:text-[var(--text-primary)]"
                }`
              }
            >
              <item.icon className="h-4 w-4 shrink-0" />
              {!collapsed && <span className="truncate">{item.label}</span>}
            </NavLink>
          ))}
        </nav>

        <div className="border-t border-[var(--border-subtle)] p-3">
          <button
            onClick={() => {
              logout();
              navigate("/login");
            }}
            className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-[var(--text-secondary)] hover:bg-red-500/10 hover:text-red-400"
          >
            <LogOut className="h-4 w-4 shrink-0" />
            {!collapsed && <span>Log out</span>}
          </button>
        </div>
      </aside>

      {/* Main Content Wrapper */}
      <div className="flex min-w-0 flex-1 flex-col">
        {/* Top Navigation Bar */}
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between gap-4 border-b border-[var(--border-subtle)] bg-[var(--bg-main)]/85 px-4 backdrop-blur-md sm:px-6">
          <div className="flex items-center gap-3 flex-1 max-w-lg">
            <button
              onClick={() => setMobileOpen(true)}
              aria-label="Open menu"
              className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-2 lg:hidden"
            >
              <Menu className="h-4 w-4" />
            </button>

            <div className="relative flex-1">
              <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--text-secondary)]" />
              <input
                type="search"
                value={searchQ}
                onChange={(e) => setSearchQ(e.target.value)}
                placeholder="Search topics, projects, assignments..."
                className="w-full rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] py-2 pl-9 pr-3 text-sm outline-none focus:border-[#7865F5]"
              />
              {searchRes && (
                <div className="aurora-card absolute left-0 right-0 top-12 z-50 max-h-80 overflow-y-auto p-3 shadow-2xl">
                  {searchRes.topics.length === 0 &&
                  searchRes.projects.length === 0 &&
                  searchRes.assignments.length === 0 ? (
                    <p className="py-2 text-center text-xs text-[var(--text-secondary)]">No matching items found.</p>
                  ) : (
                    <div className="space-y-3 text-xs">
                      {searchRes.topics.length > 0 && (
                        <div>
                          <div className="mb-1 font-mono text-[10px] uppercase text-[#35D6C0]">Topics</div>
                          {searchRes.topics.map((t) => (
                            <button
                              key={t.slug}
                              onClick={() => {
                                setSearchQ("");
                                setSearchRes(null);
                                navigate(`/app/topic/${t.slug}`);
                              }}
                              className="flex w-full items-center justify-between rounded-lg px-2.5 py-1.5 text-left hover:bg-[var(--bg-elevated)]"
                            >
                              <span>{t.title}</span>
                              <span className="font-mono text-[10px] text-[var(--text-secondary)]">{t.difficulty}</span>
                            </button>
                          ))}
                        </div>
                      )}
                      {searchRes.projects.length > 0 && (
                        <div>
                          <div className="mb-1 font-mono text-[10px] uppercase text-[#FFB86B]">Projects</div>
                          {searchRes.projects.map((p) => (
                            <button
                              key={p.slug}
                              onClick={() => {
                                setSearchQ("");
                                setSearchRes(null);
                                navigate(`/app/projects?focus=${p.slug}`);
                              }}
                              className="flex w-full items-center justify-between rounded-lg px-2.5 py-1.5 text-left hover:bg-[var(--bg-elevated)]"
                            >
                              <span>{p.title}</span>
                              <span className="font-mono text-[10px] text-[var(--text-secondary)]">{p.category}</span>
                            </button>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>

          <div className="flex items-center gap-2.5 sm:gap-3.5">
            <span className="hidden font-mono text-xs text-[var(--text-secondary)] md:inline-block">{todayLabel}</span>

            <button
              onClick={toggleTheme}
              aria-label="Toggle theme"
              className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-2 text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
            >
              {theme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>

            <div className="relative">
              <button
                onClick={() => setNotifOpen((o) => !o)}
                aria-label="Notifications"
                className="relative rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-2 text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
              >
                <Bell className="h-4 w-4" />
                {unreadCount > 0 && (
                  <span className="absolute -right-1 -top-1 flex h-4 w-4 items-center justify-center rounded-full bg-[#FFB86B] text-[10px] font-bold text-slate-950">
                    {unreadCount}
                  </span>
                )}
              </button>

              {notifOpen && (
                <div className="aurora-card absolute right-0 top-12 z-50 w-80 p-4 shadow-2xl">
                  <div className="mb-3 flex items-center justify-between">
                    <span className="font-display text-sm font-semibold">Notifications</span>
                    <button onClick={markAllRead} className="text-xs text-[#7865F5] hover:underline">
                      Mark all read
                    </button>
                  </div>
                  <div className="max-h-72 space-y-2 overflow-y-auto">
                    {notifs.length === 0 ? (
                      <p className="text-xs text-[var(--text-secondary)]">All caught up.</p>
                    ) : (
                      notifs.map((n) => (
                        <div
                          key={n.id}
                          className={`rounded-xl border p-2.5 text-xs ${
                            n.is_read
                              ? "border-[var(--border-subtle)] opacity-70"
                              : "border-[#7865F5]/30 bg-[#7865F5]/10"
                          }`}
                        >
                          <div className="font-semibold">{n.title}</div>
                          <p className="mt-0.5 text-[var(--text-secondary)]">{n.message}</p>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>

            <Link
              to="/app/profile"
              className="flex items-center gap-2 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] py-1 pl-1 pr-2.5 hover:border-[#7865F5]/40"
            >
              {user?.avatar_url ? (
                <img src={user.avatar_url} alt={user.full_name} className="h-7 w-7 rounded-lg object-cover" />
              ) : (
                <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-gradient-to-br from-[#7865F5] to-[#35D6C0] font-mono text-xs font-bold text-white">
                  {initials}
                </div>
              )}
              <span className="hidden text-xs font-medium sm:inline-block">{user?.full_name?.split(" ")[0]}</span>
            </Link>
          </div>
        </header>

        {/* Page Body */}
        <main className="flex-1 p-4 sm:p-6 lg:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
