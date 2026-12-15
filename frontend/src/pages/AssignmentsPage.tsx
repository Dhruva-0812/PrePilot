import React, { useEffect, useState } from "react";
import { CheckCircle2, ClipboardList, Code2, ExternalLink, Loader2, Plus, Send } from "lucide-react";
import { api } from "../lib/api";
import type { Assignment } from "../types";

const STATUSES: Assignment["status"][] = ["not_started", "in_progress", "submitted", "completed", "needs_revision"];

export default function AssignmentsPage() {
  const [items, setItems] = useState<Assignment[]>([]);
  const [selected, setSelected] = useState<Assignment | null>(null);
  const [filterStatus, setFilterStatus] = useState<string>("all");
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);

  // Submission state
  const [subCode, setSubCode] = useState("");
  const [subText, setSubText] = useState("");
  const [subLink, setSubLink] = useState("");
  const [subStatus, setSubStatus] = useState<Assignment["status"]>("submitted");
  const [saving, setSaving] = useState(false);

  // Create form
  const [newTitle, setNewTitle] = useState("");
  const [newSubject, setNewSubject] = useState("DSA");
  const [newDesc, setNewDesc] = useState("");
  const [newInstr, setNewInstr] = useState("");
  const [newDiff, setNewDiff] = useState("Medium");
  const [newDue, setNewDue] = useState(new Date(Date.now() + 3 * 86400000).toISOString().slice(0, 10));

  const load = () => {
    api
      .get<Assignment[]>("/api/assignments")
      .then((res) => {
        setItems(res);
        if (res.length && !selected) {
          selectAssignment(res[0]);
        }
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const selectAssignment = (a: Assignment) => {
    setSelected(a);
    setSubCode(a.submission_code || "");
    setSubText(a.submission_text || "");
    setSubLink(a.submission_link || "");
    setSubStatus(a.status);
  };

  const handleSaveSubmission = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selected) return;
    setSaving(true);
    try {
      const updated = await api.patch<Assignment>(`/api/assignments/${selected.id}`, {
        status: subStatus,
        submission_code: subCode,
        submission_text: subText,
        submission_link: subLink,
      });
      setItems((prev) => prev.map((it) => (it.id === updated.id ? updated : it)));
      setSelected(updated);
    } finally {
      setSaving(false);
    }
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    const created = await api.post<Assignment>("/api/assignments", {
      title: newTitle,
      subject: newSubject,
      description: newDesc,
      instructions: newInstr,
      difficulty: newDiff,
      due_date: newDue,
      estimated_minutes: 60,
    });
    setItems((prev) => [created, ...prev]);
    selectAssignment(created);
    setShowCreate(false);
    setNewTitle("");
    setNewDesc("");
    setNewInstr("");
  };

  const filtered = filterStatus === "all" ? items : items.filter((i) => i.status === filterStatus);

  if (loading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <Loader2 className="h-7 w-7 animate-spin text-[#7865F5]" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="font-display text-2xl font-bold sm:text-3xl">Assignments</h1>
          <p className="mt-1 text-sm text-[var(--text-secondary)]">
            Manage code submissions, analytical write-ups, and external repository links.
          </p>
        </div>
        <button onClick={() => setShowCreate((v) => !v)} className="btn-primary inline-flex items-center gap-2 px-4 py-2.5 text-sm">
          <Plus className="h-4 w-4" />
          <span>New Assignment</span>
        </button>
      </div>

      {showCreate && (
        <form onSubmit={handleCreate} className="aurora-card grid gap-4 p-5 sm:grid-cols-2">
          <input
            required
            value={newTitle}
            onChange={(e) => setNewTitle(e.target.value)}
            placeholder="Assignment title"
            className="input-field text-sm"
          />
          <div className="grid grid-cols-3 gap-2">
            <select value={newSubject} onChange={(e) => setNewSubject(e.target.value)} className="input-field text-xs">
              <option>DSA</option>
              <option>Python</option>
              <option>C</option>
              <option>GATE</option>
              <option>AI/ML</option>
            </select>
            <select value={newDiff} onChange={(e) => setNewDiff(e.target.value)} className="input-field text-xs">
              <option>Easy</option>
              <option>Medium</option>
              <option>Hard</option>
            </select>
            <input type="date" value={newDue} onChange={(e) => setNewDue(e.target.value)} className="input-field text-xs" />
          </div>
          <input
            required
            value={newDesc}
            onChange={(e) => setNewDesc(e.target.value)}
            placeholder="Short description"
            className="input-field text-sm sm:col-span-2"
          />
          <textarea
            rows={2}
            value={newInstr}
            onChange={(e) => setNewInstr(e.target.value)}
            placeholder="Instructions / acceptance criteria"
            className="input-field text-sm sm:col-span-2"
          />
          <div className="flex justify-end gap-2 sm:col-span-2">
            <button type="button" onClick={() => setShowCreate(false)} className="rounded-xl border border-[var(--border-subtle)] px-4 py-2 text-xs">
              Cancel
            </button>
            <button type="submit" className="btn-primary px-4 py-2 text-xs">
              Create Assignment
            </button>
          </div>
        </form>
      )}

      <div className="flex flex-wrap gap-2">
        <button
          onClick={() => setFilterStatus("all")}
          className={`rounded-xl px-3 py-1.5 text-xs font-medium ${
            filterStatus === "all" ? "bg-[#7865F5] text-white" : "border border-[var(--border-subtle)] bg-[var(--bg-surface)]"
          }`}
        >
          All ({items.length})
        </button>
        {STATUSES.map((st) => (
          <button
            key={st}
            onClick={() => setFilterStatus(st)}
            className={`rounded-xl px-3 py-1.5 text-xs font-medium ${
              filterStatus === st ? "bg-[#7865F5] text-white" : "border border-[var(--border-subtle)] bg-[var(--bg-surface)]"
            }`}
          >
            {st.replace("_", " ")}
          </button>
        ))}
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        {/* List */}
        <div className="space-y-3 lg:col-span-5">
          {filtered.map((a) => (
            <button
              key={a.id}
              onClick={() => selectAssignment(a)}
              className={`w-full rounded-2xl border p-4 text-left transition ${
                selected?.id === a.id
                  ? "border-[#7865F5] bg-[#7865F5]/10"
                  : "border-[var(--border-subtle)] bg-[var(--bg-surface)] hover:border-[#7865F5]/40"
              }`}
            >
              <div className="flex items-center justify-between text-[11px] font-mono">
                <span className="text-[#35D6C0]">{a.subject} · {a.difficulty}</span>
                <span className="text-[#FFB86B]">Due {a.due_date}</span>
              </div>
              <div className="mt-1.5 font-display text-base font-semibold">{a.title}</div>
              <div className="mt-2 flex items-center justify-between text-xs text-[var(--text-secondary)]">
                <span>{a.estimated_minutes} mins</span>
                <span className="rounded bg-[var(--bg-elevated)] px-2 py-0.5 font-mono text-[10px] uppercase">
                  {a.status.replace("_", " ")}
                </span>
              </div>
            </button>
          ))}
        </div>

        {/* Workspace Detail */}
        <div className="aurora-card p-6 lg:col-span-7">
          {!selected ? (
            <div className="flex h-56 flex-col items-center justify-center text-sm text-[var(--text-secondary)]">
              <ClipboardList className="mb-2 h-8 w-8 opacity-50" />
              Select an assignment to view instructions and submit work.
            </div>
          ) : (
            <form onSubmit={handleSaveSubmission} className="space-y-4">
              <div className="border-b border-[var(--border-subtle)] pb-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="font-mono text-xs text-[#35D6C0]">
                    {selected.subject} · {selected.difficulty} · {selected.estimated_minutes}m
                  </span>
                  <span className="font-mono text-xs text-[#FFB86B]">Due: {selected.due_date}</span>
                </div>
                <h2 className="mt-2 font-display text-xl font-bold">{selected.title}</h2>
                <p className="mt-1.5 text-sm text-[var(--text-secondary)]">{selected.description}</p>
                {selected.instructions && (
                  <div className="mt-3 rounded-xl bg-[var(--bg-elevated)] p-3 text-xs text-[var(--text-secondary)]">
                    <strong className="text-[var(--text-primary)]">Instructions:</strong> {selected.instructions}
                  </div>
                )}
              </div>

              <div>
                <label className="mb-1.5 flex items-center gap-1.5 text-xs font-medium text-[var(--text-secondary)]">
                  <Code2 className="h-3.5 w-3.5 text-[#7865F5]" /> Code Submission (Python / C / SQL)
                </label>
                <textarea
                  rows={6}
                  value={subCode}
                  onChange={(e) => setSubCode(e.target.value)}
                  placeholder="// Paste your verified solution here..."
                  className="input-field font-mono text-xs"
                />
              </div>

              <div>
                <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">
                  Written Explanation / Complexity Analysis
                </label>
                <textarea
                  rows={3}
                  value={subText}
                  onChange={(e) => setSubText(e.target.value)}
                  placeholder="Summarize your approach, edge cases, and time/space bounds..."
                  className="input-field text-xs"
                />
              </div>

              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <label className="mb-1.5 flex items-center gap-1.5 text-xs font-medium text-[var(--text-secondary)]">
                    <ExternalLink className="h-3.5 w-3.5" /> External Link (GitHub / Colab)
                  </label>
                  <input
                    type="url"
                    value={subLink}
                    onChange={(e) => setSubLink(e.target.value)}
                    placeholder="https://github.com/..."
                    className="input-field text-xs"
                  />
                </div>
                <div>
                  <label className="mb-1.5 block text-xs font-medium text-[var(--text-secondary)]">Status</label>
                  <select
                    value={subStatus}
                    onChange={(e) => setSubStatus(e.target.value as Assignment["status"])}
                    className="input-field text-xs"
                  >
                    {STATUSES.map((st) => (
                      <option key={st} value={st}>
                        {st.replace("_", " ")}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="flex items-center justify-between pt-2">
                {selected.submitted_at ? (
                  <span className="inline-flex items-center gap-1.5 text-xs text-[#35D6C0]">
                    <CheckCircle2 className="h-4 w-4" /> Last submitted {selected.submitted_at.slice(0, 10)}
                  </span>
                ) : (
                  <span />
                )}
                <button type="submit" disabled={saving} className="btn-primary inline-flex items-center gap-2 px-5 py-2.5 text-xs">
                  <Send className="h-3.5 w-3.5" />
                  <span>{saving ? "Saving..." : "Save Submission"}</span>
                </button>
              </div>
            </form>
          )}
        </div>
      </div>
    </div>
  );
}
