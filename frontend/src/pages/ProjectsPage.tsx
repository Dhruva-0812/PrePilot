import React, { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Bug, CheckSquare, ExternalLink, FolderGit2, Loader2, Save, Square } from "lucide-react";
import { api } from "../lib/api";
import type { ProjectItem } from "../types";

const TABS = [
  { key: "major", label: "Major Projects (2)" },
  { key: "python_mini", label: "Python Mini (12)" },
  { key: "c_mini", label: "C Mini (12)" },
  { key: "aiml_mini", label: "AI/ML Mini (12)" },
] as const;

export default function ProjectsPage() {
  const [params] = useSearchParams();
  const [projects, setProjects] = useState<ProjectItem[]>([]);
  const [activeTab, setActiveTab] = useState<(typeof TABS)[number]["key"]>("major");
  const [selected, setSelected] = useState<ProjectItem | null>(null);
  const [loading, setLoading] = useState(true);
  const [githubDraft, setGithubDraft] = useState("");
  const [evalDraft, setEvalDraft] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    api
      .get<ProjectItem[]>("/api/projects")
      .then((res) => {
        setProjects(res);
        const focusSlug = params.get("focus");
        const target = focusSlug ? res.find((p) => p.slug === focusSlug) : res[0];
        if (target) {
          setActiveTab(target.category);
          selectProject(target);
        }
      })
      .finally(() => setLoading(false));
  }, []);

  const selectProject = (p: ProjectItem) => {
    setSelected(p);
    setGithubDraft(p.github_url || "");
    setEvalDraft(p.evaluation || "");
  };

  const toggleTask = async (taskId: string) => {
    if (!selected) return;
    const nextTasks = selected.tasks.map((t) => (t.id === taskId ? { ...t, done: !t.done } : t));
    const updated = await api.patch<ProjectItem>(`/api/projects/${selected.id}`, { tasks: nextTasks });
    setProjects((prev) => prev.map((p) => (p.id === updated.id ? updated : p)));
    setSelected(updated);
  };

  const toggleBug = async (bugId: string) => {
    if (!selected) return;
    const nextBugs = selected.bugs.map((b) => (b.id === bugId ? { ...b, resolved: !b.resolved } : b));
    const updated = await api.patch<ProjectItem>(`/api/projects/${selected.id}`, { bugs: nextBugs });
    setProjects((prev) => prev.map((p) => (p.id === updated.id ? updated : p)));
    setSelected(updated);
  };

  const saveMeta = async () => {
    if (!selected) return;
    setSaving(true);
    try {
      const updated = await api.patch<ProjectItem>(`/api/projects/${selected.id}`, {
        github_url: githubDraft,
        evaluation: evalDraft,
      });
      setProjects((prev) => prev.map((p) => (p.id === updated.id ? updated : p)));
      setSelected(updated);
    } finally {
      setSaving(false);
    }
  };

  const updateStatus = async (status: ProjectItem["status"]) => {
    if (!selected) return;
    const updated = await api.patch<ProjectItem>(`/api/projects/${selected.id}`, {
      status,
      completion_percent: status === "completed" ? 100 : selected.completion_percent,
    });
    setProjects((prev) => prev.map((p) => (p.id === updated.id ? updated : p)));
    setSelected(updated);
  };

  const tabProjects = projects.filter((p) => p.category === activeTab);

  if (loading) {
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
          <h1 className="font-display text-2xl font-bold sm:text-3xl">Projects Workspace</h1>
          <p className="mt-1 text-sm text-[var(--text-secondary)]">
            2 Major Flagship Systems (PrepPilot &amp; GridSense) + 36 Mini-Projects across Python, C, and AI/ML.
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          {TABS.map((t) => (
            <button
              key={t.key}
              onClick={() => {
                setActiveTab(t.key);
                const first = projects.find((p) => p.category === t.key);
                if (first) selectProject(first);
              }}
              className={`rounded-xl px-3.5 py-2 text-xs font-semibold transition ${
                activeTab === t.key
                  ? "bg-[#7865F5] text-white"
                  : "border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-secondary)]"
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        {/* Project Cards List */}
        <div className="max-h-[72vh] space-y-3 overflow-y-auto pr-1 lg:col-span-5">
          {tabProjects.map((proj) => (
            <button
              key={proj.id}
              onClick={() => selectProject(proj)}
              className={`w-full rounded-2xl border p-4 text-left transition ${
                selected?.id === proj.id
                  ? "border-[#7865F5] bg-[#7865F5]/10"
                  : "border-[var(--border-subtle)] bg-[var(--bg-surface)] hover:border-[#7865F5]/40"
              }`}
            >
              <div className="flex items-center justify-between text-[11px] font-mono">
                <span className="text-[#35D6C0]">{proj.category.replace("_", " ").toUpperCase()}</span>
                <span className="text-[#FFB86B]">{proj.completion_percent}%</span>
              </div>
              <div className="mt-1 font-display text-sm font-bold">{proj.title}</div>
              <p className="mt-1 line-clamp-2 text-xs text-[var(--text-secondary)]">{proj.description}</p>
              <div className="mt-3 h-1.5 w-full overflow-hidden rounded-full bg-[var(--bg-elevated)]">
                <div className="h-full rounded-full bg-[#35D6C0]" style={{ width: `${proj.completion_percent}%` }} />
              </div>
            </button>
          ))}
        </div>

        {/* Selected Project Details */}
        <div className="aurora-card space-y-5 p-6 lg:col-span-7">
          {!selected ? (
            <div className="flex h-52 items-center justify-center text-sm text-[var(--text-secondary)]">
              <FolderGit2 className="mr-2 h-5 w-5" /> Select a project to inspect tasks and milestones.
            </div>
          ) : (
            <>
              <div className="flex flex-wrap items-start justify-between gap-3 border-b border-[var(--border-subtle)] pb-4">
                <div>
                  <span className="font-mono text-xs text-[#35D6C0]">{selected.category.toUpperCase()}</span>
                  <h2 className="mt-1 font-display text-xl font-bold">{selected.title}</h2>
                </div>
                <select
                  value={selected.status}
                  onChange={(e) => updateStatus(e.target.value as ProjectItem["status"])}
                  className="input-field w-auto py-1.5 text-xs"
                >
                  <option value="not_started">Not Started</option>
                  <option value="in_progress">In Progress</option>
                  <option value="completed">Completed</option>
                </select>
              </div>

              <div className="rounded-xl bg-[var(--bg-elevated)] p-4 text-xs">
                <div className="font-semibold text-[#FFB86B]">Problem Statement</div>
                <p className="mt-1 leading-relaxed text-[var(--text-secondary)]">{selected.problem_statement}</p>
              </div>

              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <div className="mb-2 font-mono text-xs uppercase text-[var(--text-secondary)]">Required Concepts</div>
                  <div className="flex flex-wrap gap-1.5">
                    {selected.required_concepts.map((c) => (
                      <span key={c} className="rounded-lg bg-[#7865F5]/15 px-2.5 py-1 text-[11px] text-[#7865F5] dark:text-[#b7adff]">
                        {c}
                      </span>
                    ))}
                  </div>
                </div>
                <div>
                  <div className="mb-2 font-mono text-xs uppercase text-[var(--text-secondary)]">Tools &amp; Stack</div>
                  <div className="flex flex-wrap gap-1.5">
                    {selected.tools.map((t) => (
                      <span key={t} className="rounded-lg bg-[#35D6C0]/15 px-2.5 py-1 font-mono text-[11px] text-[#35D6C0]">
                        {t}
                      </span>
                    ))}
                  </div>
                </div>
              </div>

              {selected.modules.length > 0 && (
                <div>
                  <div className="mb-2 font-mono text-xs uppercase text-[var(--text-secondary)]">Architecture Modules</div>
                  <div className="grid gap-2 sm:grid-cols-2">
                    {selected.modules.map((m) => (
                      <div key={m.name} className="flex items-center justify-between rounded-xl bg-[var(--bg-elevated)] px-3 py-2 text-xs">
                        <span>{m.name}</span>
                        <span className="font-mono text-[10px] text-[#35D6C0]">{m.status}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div>
                <div className="mb-2 font-mono text-xs uppercase text-[var(--text-secondary)]">
                  Implementation Tasks ({selected.tasks.filter((t) => t.done).length}/{selected.tasks.length})
                </div>
                <div className="space-y-2">
                  {selected.tasks.map((t) => (
                    <button
                      key={t.id}
                      onClick={() => toggleTask(t.id)}
                      className="flex w-full items-center gap-2.5 rounded-xl bg-[var(--bg-elevated)] px-3 py-2.5 text-left text-xs hover:bg-[var(--bg-elevated)]/80"
                    >
                      {t.done ? (
                        <CheckSquare className="h-4 w-4 shrink-0 text-[#35D6C0]" />
                      ) : (
                        <Square className="h-4 w-4 shrink-0 text-[var(--text-secondary)]" />
                      )}
                      <span className={t.done ? "line-through opacity-60" : ""}>{t.title}</span>
                    </button>
                  ))}
                </div>
              </div>

              {selected.bugs.length > 0 && (
                <div>
                  <div className="mb-2 flex items-center gap-1.5 font-mono text-xs uppercase text-[#FFB86B]">
                    <Bug className="h-3.5 w-3.5" /> Tracked Bugs
                  </div>
                  <div className="space-y-1.5">
                    {selected.bugs.map((b) => (
                      <button
                        key={b.id}
                        onClick={() => toggleBug(b.id)}
                        className="flex w-full items-center justify-between rounded-xl bg-[var(--bg-elevated)] px-3 py-2 text-xs"
                      >
                        <span className={b.resolved ? "line-through opacity-60" : ""}>{b.title}</span>
                        <span className="font-mono text-[10px] text-[#FFB86B]">
                          {b.resolved ? "RESOLVED" : b.severity}
                        </span>
                      </button>
                    ))}
                  </div>
                </div>
              )}

              <div className="space-y-3 border-t border-[var(--border-subtle)] pt-4">
                <div className="flex gap-2">
                  <input
                    type="url"
                    value={githubDraft}
                    onChange={(e) => setGithubDraft(e.target.value)}
                    placeholder="GitHub repository URL"
                    className="input-field text-xs"
                  />
                  {githubDraft && (
                    <a
                      href={githubDraft}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center rounded-xl border border-[var(--border-subtle)] px-3 text-xs hover:border-[#35D6C0]"
                    >
                      <ExternalLink className="h-4 w-4" />
                    </a>
                  )}
                </div>
                <textarea
                  rows={2}
                  value={evalDraft}
                  onChange={(e) => setEvalDraft(e.target.value)}
                  placeholder="Evaluation notes, benchmarks, or deployment checklist..."
                  className="input-field text-xs"
                />
                <button onClick={saveMeta} disabled={saving} className="btn-primary inline-flex items-center gap-2 px-4 py-2 text-xs">
                  <Save className="h-3.5 w-3.5" />
                  <span>{saving ? "Saving..." : "Save Repository & Evaluation"}</span>
                </button>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
