import React, { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  AlertTriangle,
  Bookmark,
  CheckCircle2,
  Code2,
  Copy,
  FileText,
  GraduationCap,
  HelpCircle,
  Loader2,
  Lock,
  RefreshCw,
  Sparkles,
  Video,
} from "lucide-react";
import { api } from "../lib/api";
import type { LearningPath, TopicDetail, VideoPrompt } from "../types";

export default function TopicStudioPage() {
  const { slug } = useParams<{ slug: string }>();
  const [topic, setTopic] = useState<TopicDetail | null>(null);
  const [pathTopics, setPathTopics] = useState<LearningPath | null>(null);
  const [prompts, setPrompts] = useState<VideoPrompt[]>([]);
  const [loading, setLoading] = useState(true);
  const [lockedMessage, setLockedMessage] = useState<string | null>(null);

  // Interactive tabs & state
  const [codeLang, setCodeLang] = useState<"python" | "c">("python");
  const [promptTab, setPromptTab] = useState<"python" | "c" | "aiml">("python");
  const [notes, setNotes] = useState("");
  const [savingNotes, setSavingNotes] = useState(false);
  const [copiedId, setCopiedId] = useState<number | null>(null);
  const [regeneratingType, setRegeneratingType] = useState<string | null>(null);
  const [customFocus, setCustomFocus] = useState("");

  // Assessment state
  const [answers, setAnswers] = useState<number[]>([]);
  const [quizResult, setQuizResult] = useState<{
    score: number;
    correct: number;
    total: number;
    results: { question_index: number; is_correct: boolean; explanation: string }[];
  } | null>(null);

  useEffect(() => {
    if (!slug) return;
    setLoading(true);
    setLockedMessage(null);
    setQuizResult(null);
    api
      .get<TopicDetail>(`/api/learning/topics/${slug}`)
      .then(async (t) => {
        setTopic(t);
        setNotes(t.notes || "");
        setAnswers(new Array(t.assessment.length).fill(-1));
        const [pathsRes, promptsRes] = await Promise.all([
          api.get<LearningPath[]>(`/api/learning/paths?category=${t.path_category}`),
          api.get<VideoPrompt[]>(`/api/video-prompts/topic/${t.id}`),
        ]);
        setPathTopics(pathsRes[0] || null);
        setPrompts(promptsRes);
      })
      .catch((err: unknown) => {
        setLockedMessage(err instanceof Error ? err.message : "This topic is currently locked.");
      })
      .finally(() => setLoading(false));
  }, [slug]);

  const handleMarkComplete = async () => {
    if (!topic) return;
    const res = await api.patch<{ status: string; completion_percent: number }>(
      `/api/learning/topics/${topic.slug}/progress`,
      { status: "completed", completion_percent: 100, notes }
    );
    setTopic({ ...topic, progress_status: res.status, completion_percent: res.completion_percent });
  };

  const handleSaveNotes = async () => {
    if (!topic) return;
    setSavingNotes(true);
    try {
      await api.patch(`/api/learning/topics/${topic.slug}/progress`, { notes });
    } finally {
      setSavingNotes(false);
    }
  };

  const handleSubmitAssessment = async () => {
    if (!topic) return;
    const res = await api.post<{
      score: number;
      correct: number;
      total: number;
      status: string;
      results: { question_index: number; is_correct: boolean; explanation: string }[];
    }>(`/api/learning/topics/${topic.slug}/assessment`, { answers });
    setQuizResult(res);
    setTopic({
      ...topic,
      progress_status: res.status,
      assessment_score: res.score,
      completion_percent: res.score >= 50 ? 100 : Math.max(topic.completion_percent, 50),
    });
  };

  const handleCopyPrompt = (p: VideoPrompt) => {
    navigator.clipboard.writeText(p.prompt_text);
    setCopiedId(p.id);
    setTimeout(() => setCopiedId(null), 1500);
  };

  const handleRegeneratePrompt = async (ptype: "python" | "c" | "aiml") => {
    if (!topic) return;
    setRegeneratingType(ptype);
    try {
      const updated = await api.post<VideoPrompt>("/api/video-prompts/regenerate", {
        topic_id: topic.id,
        prompt_type: ptype,
        custom_focus: customFocus,
      });
      setPrompts((prev) => prev.map((p) => (p.prompt_type === ptype ? updated : p)));
    } finally {
      setRegeneratingType(null);
    }
  };

  const togglePromptFlag = async (p: VideoPrompt, field: "saved" | "video_generated") => {
    const updated = await api.patch<VideoPrompt>(`/api/video-prompts/${p.id}`, {
      [field]: !p[field],
    });
    setPrompts((prev) => prev.map((item) => (item.id === p.id ? updated : item)));
  };

  if (loading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <Loader2 className="h-7 w-7 animate-spin text-[#7865F5]" />
      </div>
    );
  }

  if (lockedMessage || !topic) {
    return (
      <div className="aurora-card mx-auto max-w-xl p-8 text-center">
        <Lock className="mx-auto h-10 w-10 text-[#FFB86B]" />
        <h2 className="mt-3 font-display text-xl font-bold">Future Week Locked</h2>
        <p className="mt-2 text-sm text-[var(--text-secondary)]">
          {lockedMessage || "Complete and review your active week before opening future topics."}
        </p>
        <Link to="/app/learning-hub" className="btn-primary mt-5 inline-block px-5 py-2.5 text-sm">
          Return to Active Week in Learning Hub
        </Link>
      </div>
    );
  }

  const activePrompt = prompts.find((p) => p.prompt_type === promptTab);

  return (
    <div className="grid gap-6 xl:grid-cols-12">
      {/* Left Sidebar: Week & Topic Navigation */}
      <aside className="aurora-card h-fit p-4 xl:sticky xl:top-20 xl:col-span-3">
        <div className="border-b border-[var(--border-subtle)] pb-3">
          <div className="font-mono text-[11px] uppercase text-[#35D6C0]">{topic.path_title}</div>
          <div className="mt-1 text-xs text-[var(--text-secondary)]">Week &amp; Topic Navigator</div>
        </div>
        <div className="mt-3 max-h-[65vh] space-y-1.5 overflow-y-auto pr-1">
          {(pathTopics?.topics || []).map((t) =>
            t.locked ? (
              <div
                key={t.slug}
                title="Locked until previous week is reviewed"
                className="flex cursor-not-allowed items-center justify-between rounded-xl px-3 py-2 text-xs text-[var(--text-secondary)] opacity-50"
              >
                <span className="truncate">
                  W{t.week_number} · {t.title}
                </span>
                <Lock className="h-3.5 w-3.5 shrink-0" />
              </div>
            ) : (
              <Link
                key={t.slug}
                to={`/app/topic/${t.slug}`}
                className={`flex items-center justify-between rounded-xl px-3 py-2 text-xs transition ${
                  t.slug === topic.slug
                    ? "bg-[#7865F5]/20 font-semibold text-[#7865F5] dark:text-white border border-[#7865F5]/40"
                    : "text-[var(--text-secondary)] hover:bg-[var(--bg-elevated)]"
                }`}
              >
                <span className="truncate">
                  W{t.week_number} · {t.title}
                </span>
                {t.status === "completed" && <CheckCircle2 className="h-3.5 w-3.5 shrink-0 text-[#35D6C0]" />}
              </Link>
            )
          )}
        </div>
      </aside>

      {/* Main Studio Area */}
      <div className="space-y-6 xl:col-span-9">
        {/* Header & Completion Bar */}
        <section className="aurora-card p-6">
          <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
            <div>
              <div className="flex flex-wrap items-center gap-2 font-mono text-xs">
                <span className="rounded-md bg-[#7865F5]/20 px-2.5 py-0.5 text-[#7865F5] dark:text-[#b7adff]">
                  Week {topic.week_number}
                </span>
                <span className="rounded-md bg-[var(--bg-elevated)] px-2.5 py-0.5 text-[var(--text-secondary)]">
                  {topic.difficulty} · {topic.estimated_minutes} mins
                </span>
                <span className="rounded-md bg-[#35D6C0]/15 px-2.5 py-0.5 text-[#35D6C0]">
                  {topic.progress_status.replace("_", " ")} ({topic.completion_percent}%)
                </span>
              </div>
              <h1 className="mt-3 font-display text-2xl font-bold sm:text-3xl">{topic.title}</h1>
            </div>
            <button onClick={handleMarkComplete} className="btn-primary inline-flex shrink-0 items-center gap-2 px-4 py-2.5 text-sm">
              <CheckCircle2 className="h-4 w-4" />
              <span>{topic.progress_status === "completed" ? "Completed" : "Mark Topic Complete"}</span>
            </button>
          </div>

          {/* 1. Intro & 2. Learning Objectives */}
          <div className="mt-6 grid gap-5 lg:grid-cols-12">
            <div className="rounded-xl bg-[var(--bg-elevated)]/70 p-4 lg:col-span-7">
              <h2 className="font-display text-sm font-bold uppercase tracking-wider text-[#35D6C0]">
                1. Topic Introduction
              </h2>
              <p className="mt-2 text-sm leading-relaxed text-[var(--text-secondary)]">{topic.introduction}</p>
            </div>
            <div className="rounded-xl bg-[var(--bg-elevated)]/70 p-4 lg:col-span-5">
              <h2 className="font-display text-sm font-bold uppercase tracking-wider text-[#7865F5]">
                2. Learning Objectives
              </h2>
              <ul className="mt-2 space-y-1.5 text-xs text-[var(--text-secondary)]">
                {topic.learning_objectives.map((obj) => (
                  <li key={obj} className="flex items-start gap-2">
                    <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#35D6C0]" />
                    <span>{obj}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </section>

        {/* 3. Explanation, 4. Formulas, 5. Visual Diagram, 6. Step-by-Step Examples */}
        <section className="aurora-card space-y-6 p-6">
          <div>
            <h2 className="font-display text-lg font-bold">3. Detailed Theoretical Explanation</h2>
            <div className="mt-2 whitespace-pre-line text-sm leading-relaxed text-[var(--text-secondary)]">
              {topic.explanation}
            </div>
          </div>

          <div>
            <h2 className="font-display text-lg font-bold">4. Important Formulas &amp; Invariants</h2>
            <div className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {topic.formulas.map((f) => (
                <div key={f.title} className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3.5">
                  <div className="text-xs font-semibold text-[#FFB86B]">{f.title}</div>
                  <div className="mt-1.5 font-mono text-xs text-[var(--text-primary)]">{f.expression}</div>
                  <div className="mt-1 text-[11px] text-[var(--text-secondary)]">{f.note}</div>
                </div>
              ))}
            </div>
          </div>

          <div>
            <h2 className="font-display text-lg font-bold">5. Visual Execution Flow Diagram</h2>
            <div className="mt-3 flex flex-wrap items-center gap-2 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-4">
              {(topic.diagram_spec?.nodes || []).map((node, i, arr) => (
                <React.Fragment key={node}>
                  <div className="rounded-xl border border-[#7865F5]/40 bg-[#7865F5]/15 px-3 py-2 font-mono text-xs">
                    {node}
                  </div>
                  {i < arr.length - 1 && <span className="font-mono text-sm text-[#35D6C0]">→</span>}
                </React.Fragment>
              ))}
            </div>
          </div>

          <div>
            <h2 className="font-display text-lg font-bold">6. Step-by-Step Worked Examples</h2>
            <div className="mt-3 space-y-3">
              {topic.examples.map((ex) => (
                <div key={ex.title} className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-4">
                  <div className="font-display text-sm font-semibold text-[#35D6C0]">{ex.title}</div>
                  <ol className="mt-2 list-decimal space-y-1 pl-4 text-xs text-[var(--text-secondary)]">
                    {ex.steps.map((st) => (
                      <li key={st}>{st}</li>
                    ))}
                  </ol>
                  <div className="mt-2 rounded-lg bg-[var(--bg-surface)] px-3 py-1.5 font-mono text-xs">
                    Output: {ex.output}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* 7. Python & 8. C Implementations + 9. Comparison + 10. Complexity + 11. Common Mistakes */}
        <section className="aurora-card space-y-6 p-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2">
              <Code2 className="h-5 w-5 text-[#7865F5]" />
              <h2 className="font-display text-lg font-bold">7 &amp; 8. Python &amp; C Implementations</h2>
            </div>
            <div className="flex gap-1.5 rounded-xl bg-[var(--bg-elevated)] p-1">
              <button
                onClick={() => setCodeLang("python")}
                className={`rounded-lg px-3.5 py-1.5 font-mono text-xs font-semibold ${
                  codeLang === "python" ? "bg-[#35D6C0] text-slate-950" : "text-[var(--text-secondary)]"
                }`}
              >
                Python
              </button>
              <button
                onClick={() => setCodeLang("c")}
                className={`rounded-lg px-3.5 py-1.5 font-mono text-xs font-semibold ${
                  codeLang === "c" ? "bg-[#FFB86B] text-slate-950" : "text-[var(--text-secondary)]"
                }`}
              >
                C11
              </button>
            </div>
          </div>

          <pre className="overflow-x-auto rounded-xl border border-[var(--border-subtle)] bg-[#0b111e] p-5 font-mono text-xs leading-relaxed text-slate-100 sm:text-sm">
            {codeLang === "python" ? topic.python_code : topic.c_code}
          </pre>

          <div className="grid gap-4 sm:grid-cols-2">
            <div className="rounded-xl bg-[var(--bg-elevated)] p-4">
              <div className="font-mono text-xs text-[#35D6C0]">10. Time Complexity</div>
              <div className="mt-1 font-mono text-sm font-semibold">{topic.time_complexity}</div>
            </div>
            <div className="rounded-xl bg-[var(--bg-elevated)] p-4">
              <div className="font-mono text-xs text-[#7865F5]">10. Space Complexity</div>
              <div className="mt-1 font-mono text-sm font-semibold">{topic.space_complexity}</div>
            </div>
          </div>

          <div>
            <h3 className="font-display text-base font-bold">9. Python vs C Comparison</h3>
            <div className="mt-2 overflow-x-auto rounded-xl border border-[var(--border-subtle)]">
              <table className="w-full text-left text-xs">
                <thead className="bg-[var(--bg-elevated)] font-mono text-[11px] uppercase text-[var(--text-secondary)]">
                  <tr>
                    <th className="p-3">Dimension</th>
                    <th className="p-3 text-[#35D6C0]">Python</th>
                    <th className="p-3 text-[#FFB86B]">C</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[var(--border-subtle)]">
                  {topic.py_vs_c_comparison.map((row) => (
                    <tr key={row.aspect}>
                      <td className="p-3 font-medium">{row.aspect}</td>
                      <td className="p-3 text-[var(--text-secondary)]">{row.python}</td>
                      <td className="p-3 text-[var(--text-secondary)]">{row.c}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div>
            <h3 className="flex items-center gap-2 font-display text-base font-bold text-[#FFB86B]">
              <AlertTriangle className="h-4 w-4" /> 11. Common Mistakes to Avoid
            </h3>
            <ul className="mt-2 list-disc space-y-1 pl-5 text-xs text-[var(--text-secondary)]">
              {topic.common_mistakes.map((m) => (
                <li key={m}>{m}</li>
              ))}
            </ul>
          </div>
        </section>

        {/* Dedicated GEMINI AI VIDEO PROMPT GENERATOR */}
        <section className="aurora-card border border-[#7865F5]/40 p-6">
          <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
            <div className="flex items-center gap-2.5">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#7865F5]/20 text-[#7865F5]">
                <Video className="h-5 w-5" />
              </div>
              <div>
                <h2 className="font-display text-lg font-bold">Gemini AI Video Prompt Generator</h2>
                <p className="text-xs text-[var(--text-secondary)]">
                  Three distinct structured video scripts (Python, C, AI/ML) generated securely via backend.
                </p>
              </div>
            </div>

            <div className="flex gap-1.5 rounded-xl bg-[var(--bg-elevated)] p-1">
              {(["python", "c", "aiml"] as const).map((tab) => (
                <button
                  key={tab}
                  onClick={() => setPromptTab(tab)}
                  className={`rounded-lg px-3 py-1.5 font-mono text-xs font-semibold uppercase ${
                    promptTab === tab ? "bg-[#7865F5] text-white" : "text-[var(--text-secondary)]"
                  }`}
                >
                  {tab === "aiml" ? "AI/ML" : tab}
                </button>
              ))}
            </div>
          </div>

          {activePrompt && (
            <div className="mt-4 space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                <div className="flex items-center gap-2 font-mono text-[11px] text-[var(--text-secondary)]">
                  <Sparkles className="h-3.5 w-3.5 text-[#35D6C0]" />
                  <span>Source: {activePrompt.generated_via}</span>
                  <span>· Regen count: {activePrompt.regenerated_count}</span>
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  <button
                    onClick={() => handleCopyPrompt(activePrompt)}
                    className="inline-flex items-center gap-1 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 py-1.5 text-xs"
                  >
                    <Copy className="h-3.5 w-3.5" />
                    <span>{copiedId === activePrompt.id ? "Copied!" : "Copy"}</span>
                  </button>
                  <button
                    onClick={() => togglePromptFlag(activePrompt, "saved")}
                    className={`inline-flex items-center gap-1 rounded-lg border px-2.5 py-1.5 text-xs ${
                      activePrompt.saved
                        ? "border-[#7865F5] bg-[#7865F5]/20 text-[#7865F5] dark:text-white"
                        : "border-[var(--border-subtle)] bg-[var(--bg-elevated)]"
                    }`}
                  >
                    <Bookmark className="h-3.5 w-3.5" />
                    <span>{activePrompt.saved ? "Saved" : "Save"}</span>
                  </button>
                  <button
                    onClick={() => togglePromptFlag(activePrompt, "video_generated")}
                    className={`inline-flex items-center gap-1 rounded-lg border px-2.5 py-1.5 text-xs ${
                      activePrompt.video_generated
                        ? "border-[#35D6C0] bg-[#35D6C0]/20 text-[#35D6C0]"
                        : "border-[var(--border-subtle)] bg-[var(--bg-elevated)]"
                    }`}
                  >
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    <span>{activePrompt.video_generated ? "Video Generated" : "Mark Video Generated"}</span>
                  </button>
                  <button
                    onClick={() => handleRegeneratePrompt(promptTab)}
                    disabled={regeneratingType === promptTab}
                    className="btn-primary inline-flex items-center gap-1 px-3 py-1.5 text-xs"
                  >
                    <RefreshCw className={`h-3.5 w-3.5 ${regeneratingType === promptTab ? "animate-spin" : ""}`} />
                    <span>Regenerate</span>
                  </button>
                </div>
              </div>

              <div className="flex gap-2">
                <input
                  type="text"
                  value={customFocus}
                  onChange={(e) => setCustomFocus(e.target.value)}
                  placeholder="Optional custom focus for regeneration (e.g., emphasize pointer edge cases)..."
                  className="input-field py-1.5 text-xs"
                />
              </div>

              <pre className="max-h-96 overflow-y-auto whitespace-pre-wrap rounded-xl border border-[var(--border-subtle)] bg-[#0b111e] p-4 font-mono text-xs leading-relaxed text-slate-200">
                {activePrompt.prompt_text}
              </pre>
            </div>
          )}
        </section>

        {/* 12. Practice Questions, 13. Interview Questions, 14. GATE PYQs */}
        <section className="aurora-card space-y-6 p-6">
          <div>
            <h2 className="flex items-center gap-2 font-display text-lg font-bold">
              <HelpCircle className="h-5 w-5 text-[#35D6C0]" /> 12 &amp; 13. Practice &amp; Interview Questions
            </h2>
            <div className="mt-3 grid gap-4 md:grid-cols-2">
              <div className="space-y-3">
                <div className="font-mono text-xs uppercase text-[#35D6C0]">Practice Drills</div>
                {topic.practice_questions.map((pq, idx) => (
                  <details key={idx} className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3.5 text-xs">
                    <summary className="cursor-pointer font-semibold">{pq.question}</summary>
                    <p className="mt-2 text-[#FFB86B]">Hint: {pq.hint}</p>
                    <p className="mt-1 text-[var(--text-secondary)]">Solution: {pq.solution}</p>
                  </details>
                ))}
              </div>
              <div className="space-y-3">
                <div className="font-mono text-xs uppercase text-[#7865F5]">Technical Interview Q&amp;A</div>
                {topic.interview_questions.map((iq, idx) => (
                  <details key={idx} className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3.5 text-xs">
                    <summary className="cursor-pointer font-semibold">{iq.question}</summary>
                    <p className="mt-2 text-[var(--text-secondary)]">{iq.answer}</p>
                  </details>
                ))}
              </div>
            </div>
          </div>

          {topic.gate_pyqs.length > 0 && (
            <div>
              <h3 className="flex items-center gap-2 font-display text-base font-bold">
                <GraduationCap className="h-5 w-5 text-[#FFB86B]" /> 14. GATE Previous Year Questions
              </h3>
              <div className="mt-3 space-y-3">
                {topic.gate_pyqs.map((pyq, i) => (
                  <div key={i} className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-4 text-xs">
                    <span className="rounded bg-[#FFB86B]/20 px-2 py-0.5 font-mono text-[10px] font-bold text-[#FFB86B]">
                      {pyq.year}
                    </span>
                    <p className="mt-2 text-sm font-medium">{pyq.question}</p>
                    <div className="mt-2 grid gap-1.5 sm:grid-cols-2">
                      {pyq.options.map((opt) => (
                        <div key={opt} className="rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-3 py-1.5">
                          {opt}
                        </div>
                      ))}
                    </div>
                    <details className="mt-2.5 text-[#35D6C0]">
                      <summary className="cursor-pointer font-semibold">Reveal Answer &amp; Explanation</summary>
                      <p className="mt-1 font-mono">Answer: {pyq.answer}</p>
                      <p className="mt-1 text-[var(--text-secondary)]">{pyq.explanation}</p>
                    </details>
                  </div>
                ))}
              </div>
            </div>
          )}
        </section>

        {/* 15. Topic Completion Assessment & Personal Notes */}
        <div className="grid gap-6 lg:grid-cols-12">
          <section className="aurora-card p-6 lg:col-span-7">
            <h2 className="font-display text-lg font-bold">15. Topic Completion Assessment</h2>
            <p className="mt-1 text-xs text-[var(--text-secondary)]">
              Score 50%+ to mark this topic completed and log a verified study session.
            </p>
            <div className="mt-4 space-y-4">
              {topic.assessment.map((q, qIdx) => (
                <div key={qIdx} className="rounded-xl bg-[var(--bg-elevated)] p-4 text-xs">
                  <div className="font-semibold">
                    {qIdx + 1}. {q.question}
                  </div>
                  <div className="mt-2.5 space-y-1.5">
                    {q.options.map((opt, oIdx) => (
                      <label
                        key={oIdx}
                        className={`flex cursor-pointer items-center gap-2 rounded-lg border px-3 py-2 ${
                          answers[qIdx] === oIdx
                            ? "border-[#7865F5] bg-[#7865F5]/15"
                            : "border-[var(--border-subtle)] bg-[var(--bg-surface)]"
                        }`}
                      >
                        <input
                          type="radio"
                          name={`q-${qIdx}`}
                          checked={answers[qIdx] === oIdx}
                          onChange={() => {
                            const next = [...answers];
                            next[qIdx] = oIdx;
                            setAnswers(next);
                          }}
                          className="accent-[#7865F5]"
                        />
                        <span>{opt}</span>
                      </label>
                    ))}
                  </div>
                </div>
              ))}
              <button onClick={handleSubmitAssessment} className="btn-primary px-5 py-2.5 text-xs">
                Submit Assessment
              </button>

              {quizResult && (
                <div className="rounded-xl border border-[#35D6C0]/40 bg-[#35D6C0]/10 p-4 text-xs">
                  <div className="font-display text-sm font-bold text-[#35D6C0]">
                    Score: {quizResult.score}% ({quizResult.correct}/{quizResult.total} correct)
                  </div>
                  {quizResult.results.map((r) => (
                    <p key={r.question_index} className="mt-1 text-[var(--text-secondary)]">
                      Q{r.question_index + 1}: {r.is_correct ? "Correct" : "Incorrect"} — {r.explanation}
                    </p>
                  ))}
                </div>
              )}
            </div>
          </section>

          <section className="aurora-card flex flex-col justify-between p-6 lg:col-span-5">
            <div>
              <h2 className="flex items-center gap-2 font-display text-lg font-bold">
                <FileText className="h-5 w-5 text-[#7865F5]" /> Studio Notes &amp; Assignment Link
              </h2>
              <textarea
                rows={8}
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="Write key formulas, edge cases, or Python/C observations for revision..."
                className="input-field mt-3 text-xs leading-relaxed"
              />
            </div>
            <div className="mt-4 flex items-center justify-between gap-2">
              <button onClick={handleSaveNotes} disabled={savingNotes} className="btn-primary px-4 py-2 text-xs">
                {savingNotes ? "Saving..." : "Save Notes"}
              </button>
              <Link to="/app/assignments" className="text-xs font-medium text-[#35D6C0] hover:underline">
                Open Assignments →
              </Link>
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}
