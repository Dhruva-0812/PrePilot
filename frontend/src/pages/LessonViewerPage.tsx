import React, { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  ArrowLeft,
  CheckCircle2,
  Code2,
  Copy,
  FileText,
  FolderGit2,
  GraduationCap,
  HelpCircle,
  Loader2,
  Sparkles,
  Video,
} from "lucide-react";
import { api } from "../lib/api";
import type { DailyPlanBundle } from "../types";

export default function LessonViewerPage() {
  const { planId } = useParams<{ planId?: string }>();
  const [bundle, setBundle] = useState<DailyPlanBundle | null>(null);
  const [loading, setLoading] = useState(true);
  const [codeTab, setCodeTab] = useState<"python" | "c">("python");
  const [promptTab, setPromptTab] = useState<"python" | "c" | "aiml">("python");
  const [copiedKey, setCopiedKey] = useState<string | null>(null);
  const [revealedPractice, setRevealedPractice] = useState<Record<number, boolean>>({});
  const [revealedGate, setRevealedGate] = useState<Record<number, boolean>>({});
  const [answers, setAnswers] = useState<number[]>([]);
  const [quizResult, setQuizResult] = useState<{
    score: number;
    correct: number;
    total: number;
    plan_status: string;
    results: { question_index: number; is_correct: boolean; explanation: string }[];
  } | null>(null);

  useEffect(() => {
    setLoading(true);
    setQuizResult(null);
    const endpoint = planId ? `/api/plans/${planId}` : "/api/plans/today";
    api
      .get<DailyPlanBundle>(endpoint)
      .then((res) => {
        setBundle(res);
        const qCount = res.lesson?.daily_assessment?.length || 0;
        setAnswers(res.lesson?.assessment_answers || new Array(qCount).fill(-1));
      })
      .finally(() => setLoading(false));
  }, [planId]);

  const copyText = (key: string, value: string) => {
    navigator.clipboard.writeText(value);
    setCopiedKey(key);
    setTimeout(() => setCopiedKey(null), 1500);
  };

  const handleSubmitQuiz = async () => {
    if (!bundle) return;
    const res = await api.post<{
      score: number;
      correct: number;
      total: number;
      plan_status: string;
      results: { question_index: number; is_correct: boolean; explanation: string }[];
    }>(`/api/plans/${bundle.plan.id}/assessment`, { answers });
    setQuizResult(res);
  };

  if (loading || !bundle || !bundle.lesson) {
    return (
      <div className="flex h-64 items-center justify-center">
        <Loader2 className="h-7 w-7 animate-spin text-[#7865F5]" />
      </div>
    );
  }

  const { plan, lesson } = bundle;
  const promptText = lesson.video_prompts?.[promptTab] || "";

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Link
          to="/app/daily-mission"
          className="inline-flex items-center gap-2 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-3.5 py-2 text-xs font-medium hover:border-[#7865F5]"
        >
          <ArrowLeft className="h-3.5 w-3.5" />
          Back to Daily Mission
        </Link>
        <div className="flex items-center gap-2 font-mono text-xs">
          <span className="rounded-md bg-[#7865F5]/20 px-2.5 py-1 text-[#7865F5] dark:text-[#b7adff]">
            {plan.plan_date}
          </span>
          <span className="rounded-md bg-[#35D6C0]/15 px-2.5 py-1 text-[#35D6C0]">
            {lesson.subject}
          </span>
          <span className="rounded-md bg-[var(--bg-elevated)] px-2.5 py-1 text-[var(--text-secondary)]">
            {lesson.generated_via}
          </span>
        </div>
      </div>

      {/* Header & Objectives */}
      <section className="aurora-card p-6">
        <h1 className="font-display text-2xl font-bold sm:text-3xl">{lesson.topic}</h1>
        <div className="mt-4 rounded-xl bg-[var(--bg-elevated)]/70 p-4">
          <h2 className="font-mono text-xs font-bold uppercase tracking-wider text-[#35D6C0]">
            Learning Objectives
          </h2>
          <ul className="mt-2.5 grid gap-2 sm:grid-cols-2">
            {lesson.learning_objectives.map((obj, idx) => (
              <li key={idx} className="flex items-start gap-2 text-sm text-[var(--text-secondary)]">
                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[#35D6C0]" />
                <span>{obj}</span>
              </li>
            ))}
          </ul>
        </div>
      </section>

      {/* Detailed Explanation */}
      <section className="aurora-card p-6">
        <div className="flex items-center gap-2 text-[#7865F5] dark:text-[#b7adff]">
          <FileText className="h-4 w-4" />
          <h2 className="font-display text-lg font-bold">Detailed Explanation</h2>
        </div>
        <div className="mt-3 whitespace-pre-line text-sm leading-relaxed text-[var(--text-secondary)]">
          {lesson.detailed_explanation}
        </div>
      </section>

      {/* Examples & Important Formulas */}
      <section className="grid gap-6 lg:grid-cols-2">
        <div className="aurora-card p-6">
          <h2 className="font-display text-lg font-bold text-[#35D6C0]">Worked Examples</h2>
          <div className="mt-4 space-y-4">
            {lesson.examples.map((ex, i) => (
              <div key={i} className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/50 p-4">
                <div className="font-semibold text-sm">{ex.title}</div>
                <ol className="mt-2 space-y-1 text-xs text-[var(--text-secondary)]">
                  {ex.steps.map((st, idx) => (
                    <li key={idx}>{st}</li>
                  ))}
                </ol>
                <div className="mt-2 rounded-lg bg-[#35D6C0]/10 px-3 py-1.5 font-mono text-xs text-[#35D6C0]">
                  Output: {ex.output}
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="aurora-card p-6">
          <h2 className="font-display text-lg font-bold text-[#FFB86B]">Important Formulas</h2>
          <div className="mt-4 space-y-3">
            {lesson.important_formulas.map((f, i) => (
              <div key={i} className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/50 p-4">
                <div className="text-xs font-semibold text-[#FFB86B]">{f.title}</div>
                <div className="mt-1.5 font-mono text-sm font-bold">{f.expression}</div>
                {f.note && <div className="mt-1 text-xs text-[var(--text-secondary)]">{f.note}</div>}
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Python & C Implementation + Comparison */}
      <section className="aurora-card p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <Code2 className="h-5 w-5 text-[#7865F5]" />
            <h2 className="font-display text-lg font-bold">Python &amp; C Implementations</h2>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setCodeTab("python")}
              className={`rounded-xl px-3.5 py-1.5 text-xs font-semibold ${
                codeTab === "python" ? "bg-[#35D6C0] text-slate-950" : "bg-[var(--bg-elevated)] text-[var(--text-secondary)]"
              }`}
            >
              Python
            </button>
            <button
              onClick={() => setCodeTab("c")}
              className={`rounded-xl px-3.5 py-1.5 text-xs font-semibold ${
                codeTab === "c" ? "bg-[#FFB86B] text-slate-950" : "bg-[var(--bg-elevated)] text-[var(--text-secondary)]"
              }`}
            >
              C
            </button>
            <button
              onClick={() =>
                copyText(
                  "code",
                  codeTab === "python" ? lesson.python_implementation : lesson.c_implementation
                )
              }
              className="inline-flex items-center gap-1 rounded-xl border border-[var(--border-subtle)] px-3 py-1.5 text-xs"
            >
              <Copy className="h-3.5 w-3.5" />
              {copiedKey === "code" ? "Copied" : "Copy"}
            </button>
          </div>
        </div>

        <pre className="mt-4 overflow-x-auto rounded-xl border border-[var(--border-subtle)] bg-[#0b1020] p-4 font-mono text-xs text-slate-100">
          <code>{codeTab === "python" ? lesson.python_implementation : lesson.c_implementation}</code>
        </pre>

        <h3 className="mt-6 font-display text-base font-bold">Python vs C Comparison</h3>
        <div className="mt-3 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-[var(--border-subtle)] text-[var(--text-secondary)]">
                <th className="py-2 pr-4">Aspect</th>
                <th className="py-2 pr-4 text-[#35D6C0]">Python</th>
                <th className="py-2 text-[#FFB86B]">C</th>
              </tr>
            </thead>
            <tbody>
              {lesson.python_c_comparison.map((row, idx) => (
                <tr key={idx} className="border-b border-[var(--border-subtle)]/50">
                  <td className="py-2.5 pr-4 font-semibold">{row.aspect}</td>
                  <td className="py-2.5 pr-4 text-[var(--text-secondary)]">{row.python}</td>
                  <td className="py-2.5 text-[var(--text-secondary)]">{row.c}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Practice, GATE & Interview Questions */}
      <section className="grid gap-6 lg:grid-cols-3">
        <div className="aurora-card p-5">
          <h2 className="font-display text-base font-bold text-[#35D6C0]">Practice Questions</h2>
          <div className="mt-3 space-y-3">
            {lesson.practice_questions.map((pq, idx) => (
              <div key={idx} className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/40 p-3 text-xs">
                <div className="font-semibold">{pq.question}</div>
                {pq.hint && <div className="mt-1 text-[var(--text-secondary)]">Hint: {pq.hint}</div>}
                <button
                  onClick={() => setRevealedPractice((p) => ({ ...p, [idx]: !p[idx] }))}
                  className="mt-2 text-[#7865F5] hover:underline"
                >
                  {revealedPractice[idx] ? "Hide Solution" : "Reveal Solution"}
                </button>
                {revealedPractice[idx] && (
                  <div className="mt-1.5 rounded bg-[var(--bg-surface)] p-2 text-[#35D6C0]">
                    {pq.solution}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>

        <div className="aurora-card p-5">
          <div className="flex items-center gap-2 text-[#7865F5] dark:text-[#b7adff]">
            <GraduationCap className="h-4 w-4" />
            <h2 className="font-display text-base font-bold">GATE Questions</h2>
          </div>
          <div className="mt-3 space-y-3">
            {lesson.gate_questions.length === 0 ? (
              <p className="text-xs text-[var(--text-secondary)]">No GATE PYQs mapped to this module.</p>
            ) : (
              lesson.gate_questions.map((gq, idx) => (
                <div key={idx} className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/40 p-3 text-xs">
                  <div className="font-mono text-[10px] text-[#7865F5]">{gq.year}</div>
                  <div className="mt-1 font-semibold">{gq.question}</div>
                  <ul className="mt-2 space-y-1 text-[var(--text-secondary)]">
                    {gq.options.map((opt, oi) => (
                      <li key={oi}>• {opt}</li>
                    ))}
                  </ul>
                  <button
                    onClick={() => setRevealedGate((p) => ({ ...p, [idx]: !p[idx] }))}
                    className="mt-2 text-[#35D6C0] hover:underline"
                  >
                    {revealedGate[idx] ? "Hide Answer" : "Show Answer & Explanation"}
                  </button>
                  {revealedGate[idx] && (
                    <div className="mt-1.5 rounded bg-[var(--bg-surface)] p-2">
                      <div className="font-semibold text-[#35D6C0]">Answer: {gq.answer}</div>
                      <p className="mt-1 text-[var(--text-secondary)]">{gq.explanation}</p>
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        </div>

        <div className="aurora-card p-5">
          <div className="flex items-center gap-2 text-[#FFB86B]">
            <HelpCircle className="h-4 w-4" />
            <h2 className="font-display text-base font-bold">Interview Questions</h2>
          </div>
          <div className="mt-3 space-y-3">
            {lesson.interview_questions.map((iq, idx) => (
              <div key={idx} className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/40 p-3 text-xs">
                <div className="font-semibold">{iq.question}</div>
                <p className="mt-1.5 text-[var(--text-secondary)]">{iq.answer}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Major-Project Implementation Task & 3 Gemini Video Prompts */}
      <section className="grid gap-6 lg:grid-cols-12">
        <div className="aurora-card p-6 lg:col-span-5">
          <div className="flex items-center gap-2 text-[#7865F5]">
            <FolderGit2 className="h-5 w-5" />
            <h2 className="font-display text-lg font-bold">Major-Project Task</h2>
          </div>
          <div className="mt-3 rounded-xl border border-[#7865F5]/30 bg-[#7865F5]/10 p-4">
            <div className="font-mono text-[11px] uppercase text-[#35D6C0]">
              {lesson.major_project_task.project_name} · {lesson.major_project_task.module}
            </div>
            <h3 className="mt-1.5 font-display text-base font-bold">
              {lesson.major_project_task.task_title}
            </h3>
            <p className="mt-1.5 text-xs text-[var(--text-secondary)]">
              {lesson.major_project_task.description}
            </p>
            {(lesson.major_project_task.deliverables || []).length > 0 && (
              <ul className="mt-3 space-y-1 text-xs">
                {lesson.major_project_task.deliverables.map((d, i) => (
                  <li key={i} className="flex items-center gap-1.5 text-[#35D6C0]">
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    <span>{d}</span>
                  </li>
                ))}
              </ul>
            )}
          </div>
          <Link
            to="/app/projects"
            className="mt-4 inline-flex items-center gap-1.5 text-xs font-semibold text-[#7865F5] hover:underline"
          >
            Open Projects Workspace →
          </Link>
        </div>

        <div className="aurora-card p-6 lg:col-span-7">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Video className="h-5 w-5 text-[#35D6C0]" />
              <h2 className="font-display text-lg font-bold">3 Gemini Video Prompts</h2>
            </div>
            <div className="flex items-center gap-1.5">
              {(["python", "c", "aiml"] as const).map((pt) => (
                <button
                  key={pt}
                  onClick={() => setPromptTab(pt)}
                  className={`rounded-lg px-3 py-1 font-mono text-xs uppercase ${
                    promptTab === pt
                      ? "bg-[#7865F5] text-white"
                      : "bg-[var(--bg-elevated)] text-[var(--text-secondary)]"
                  }`}
                >
                  {pt === "aiml" ? "AI/ML" : pt}
                </button>
              ))}
              <button
                onClick={() => copyText("prompt", promptText)}
                className="inline-flex items-center gap-1 rounded-lg border border-[var(--border-subtle)] px-2.5 py-1 text-xs"
              >
                <Copy className="h-3 w-3" />
                {copiedKey === "prompt" ? "Copied" : "Copy"}
              </button>
            </div>
          </div>
          <pre className="mt-4 max-h-64 overflow-y-auto whitespace-pre-wrap rounded-xl border border-[var(--border-subtle)] bg-[#0b1020] p-4 font-mono text-xs text-slate-200">
            {promptText}
          </pre>
        </div>
      </section>

      {/* Daily Assessment */}
      <section className="aurora-card p-6">
        <div className="flex items-center justify-between border-b border-[var(--border-subtle)] pb-4">
          <div className="flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-[#7865F5]" />
            <h2 className="font-display text-lg font-bold">Daily Assessment</h2>
          </div>
          {lesson.assessment_score !== null && !quizResult && (
            <span className="font-mono text-xs text-[#35D6C0]">
              Previous Score: {lesson.assessment_score}%
            </span>
          )}
        </div>

        <div className="mt-4 space-y-4">
          {lesson.daily_assessment.map((q, qi) => (
            <div key={qi} className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/40 p-4">
              <div className="text-sm font-semibold">
                {qi + 1}. {q.question}
              </div>
              <div className="mt-2.5 grid gap-2 sm:grid-cols-2">
                {q.options.map((opt, oi) => (
                  <button
                    key={oi}
                    onClick={() =>
                      setAnswers((prev) => {
                        const next = [...prev];
                        next[qi] = oi;
                        return next;
                      })
                    }
                    className={`rounded-xl border px-3 py-2 text-left text-xs transition ${
                      answers[qi] === oi
                        ? "border-[#7865F5] bg-[#7865F5]/20 font-semibold"
                        : "border-[var(--border-subtle)] bg-[var(--bg-surface)] hover:border-[#7865F5]/40"
                    }`}
                  >
                    {opt}
                  </button>
                ))}
              </div>
              {quizResult?.results[qi] && (
                <div
                  className={`mt-2 text-xs ${
                    quizResult.results[qi].is_correct ? "text-[#35D6C0]" : "text-[#FFB86B]"
                  }`}
                >
                  {quizResult.results[qi].is_correct ? "Correct! " : "Incorrect. "}
                  {quizResult.results[qi].explanation}
                </div>
              )}
            </div>
          ))}
        </div>

        <div className="mt-5 flex flex-wrap items-center justify-between gap-3">
          <button onClick={handleSubmitQuiz} className="btn-primary px-5 py-2.5 text-sm">
            Submit Daily Assessment
          </button>
          {quizResult && (
            <div className="rounded-xl border border-[#35D6C0]/40 bg-[#35D6C0]/10 px-4 py-2 font-mono text-sm font-bold text-[#35D6C0]">
              Score: {quizResult.score}% ({quizResult.correct}/{quizResult.total}) · Status:{" "}
              {quizResult.plan_status}
            </div>
          )}
        </div>
      </section>
    </div>
  );
}
