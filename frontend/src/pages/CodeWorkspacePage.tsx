import React, { useCallback, useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import Editor from "@monaco-editor/react";
import {
  AlertTriangle,
  CheckCircle2,
  Clock,
  Code2,
  Copy,
  History,
  Loader2,
  Play,
  ShieldCheck,
  Sparkles,
  Terminal,
  XCircle,
} from "lucide-react";
import { api } from "../lib/api";
import { useTheme } from "../context/ThemeContext";
import type { CodeProblem, CodeSubmission } from "../types";

export default function CodeWorkspacePage() {
  const { theme } = useTheme();
  const [searchParams] = useSearchParams();
  const [problems, setProblems] = useState<CodeProblem[]>([]);
  const [selectedSlug, setSelectedSlug] = useState<string>("two-sum-sorted-input");
  const [language, setLanguage] = useState<"python" | "c">("python");
  const [code, setCode] = useState<string>("");
  const [customTitle, setCustomTitle] = useState<string>("Custom Coding Challenge");
  const [customStatement, setCustomStatement] = useState<string>("");
  const [customInput, setCustomInput] = useState<string>("");
  const [customExpected, setCustomExpected] = useState<string>("");

  const [submitting, setSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [activeSubmission, setActiveSubmission] = useState<CodeSubmission | null>(null);
  const [history, setHistory] = useState<CodeSubmission[]>([]);
  const [activeTab, setActiveTab] = useState<"review" | "tests" | "history">("review");
  const [loading, setLoading] = useState(true);
  const [copiedOpt, setCopiedOpt] = useState(false);

  const loadInitial = useCallback(async () => {
    try {
      const [probs, hist] = await Promise.all([
        api.get<CodeProblem[]>("/api/code/problems"),
        api.get<CodeSubmission[]>("/api/code/submissions?limit=20"),
      ]);
      setProblems(probs);
      setHistory(hist);
      const paramSlug = searchParams.get("problem");
      const matched = probs.find((p) => p.slug === paramSlug) || probs[0];
      if (matched) {
        setSelectedSlug(matched.slug);
        setCode(matched.starter_python);
      }
      if (hist.length > 0) {
        setActiveSubmission(hist[0]);
      }
    } finally {
      setLoading(false);
    }
  }, [searchParams]);

  useEffect(() => {
    loadInitial();
  }, [loadInitial]);

  const currentProblem = problems.find((p) => p.slug === selectedSlug) || null;

  const handleSelectProblem = (slug: string) => {
    setSelectedSlug(slug);
    setErrorMsg("");
    if (slug === "__custom__") {
      setCode(
        language === "python"
          ? "import sys\nprint(sys.stdin.read().strip())\n"
          : "#include <stdio.h>\nint main(void) {\n    printf(\"hello\\n\");\n    return 0;\n}\n"
      );
      return;
    }
    const found = problems.find((p) => p.slug === slug);
    if (found) {
      setCode(language === "python" ? found.starter_python : found.starter_c);
    }
  };

  const handleLanguageChange = (nextLang: "python" | "c") => {
    setLanguage(nextLang);
    if (currentProblem) {
      setCode(nextLang === "python" ? currentProblem.starter_python : currentProblem.starter_c);
    }
  };

  const handleSubmitCode = async () => {
    setSubmitting(true);
    setErrorMsg("");
    try {
      const isCustom = selectedSlug === "__custom__";
      const payload = isCustom
        ? {
            language,
            problem_title: customTitle || "Custom Coding Challenge",
            problem_statement: customStatement || "Evaluate custom Python/C implementation.",
            source_code: code,
            test_cases: customExpected.trim()
              ? [{ name: "Custom Case 1", input_data: customInput, expected_output: customExpected }]
              : [],
          }
        : {
            language,
            problem_slug: currentProblem?.slug,
            problem_title: currentProblem?.title || "Coding Challenge",
            problem_statement: currentProblem?.problem_statement || "",
            source_code: code,
            test_cases: currentProblem?.test_cases || [],
          };

      const res = await api.post<CodeSubmission>("/api/code/submit", payload);
      setActiveSubmission(res);
      setHistory((prev) => [res, ...prev.filter((h) => h.id !== res.id)]);
      setActiveTab("tests");
    } catch (err: unknown) {
      setErrorMsg(err instanceof Error ? err.message : "Code submission failed.");
    } finally {
      setSubmitting(false);
    }
  };

  const loadSubmissionIntoEditor = (sub: CodeSubmission) => {
    setActiveSubmission(sub);
    setLanguage(sub.language);
    setCode(sub.source_code);
    if (sub.problem_slug && problems.some((p) => p.slug === sub.problem_slug)) {
      setSelectedSlug(sub.problem_slug);
    }
    setActiveTab("review");
  };

  if (loading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <Loader2 className="h-7 w-7 animate-spin text-[#7865F5]" />
      </div>
    );
  }

  const review = activeSubmission?.ai_review;

  return (
    <div className="space-y-6">
      {/* Header */}
      <section className="aurora-card p-6">
        <div className="flex flex-col justify-between gap-4 lg:flex-row lg:items-center">
          <div>
            <div className="inline-flex items-center gap-2 rounded-full bg-[#7865F5]/15 px-3 py-1 font-mono text-xs text-[#7865F5] dark:text-[#b7adff]">
              <ShieldCheck className="h-3.5 w-3.5 text-[#35D6C0]" />
              <span>Pipeline 2 · Isolated Sandbox Execution &amp; AI Code Reviewer</span>
            </div>
            <h1 className="mt-2 font-display text-2xl font-bold sm:text-3xl">
              Monaco Code Lab &amp; AI Reviewer
            </h1>
            <p className="mt-1 text-sm text-[var(--text-secondary)]">
              Execute Python &amp; C submissions against isolated test cases, then get structured Gemini feedback grounded in actual stdout/stderr.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <select
              value={selectedSlug}
              onChange={(e) => handleSelectProblem(e.target.value)}
              className="input-field w-auto min-w-[240px] py-2 text-xs"
            >
              {problems.map((p) => (
                <option key={p.slug} value={p.slug}>
                  [{p.difficulty}] {p.title}
                </option>
              ))}
              <option value="__custom__">Custom Sandbox Problem</option>
            </select>
            <div className="flex rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-1">
              {(["python", "c"] as const).map((lang) => (
                <button
                  key={lang}
                  onClick={() => handleLanguageChange(lang)}
                  className={`rounded-lg px-3 py-1 font-mono text-xs font-semibold uppercase ${
                    language === lang
                      ? "bg-[#7865F5] text-white"
                      : "text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
                  }`}
                >
                  {lang}
                </button>
              ))}
            </div>
            <button
              onClick={handleSubmitCode}
              disabled={submitting || !code.trim()}
              className="btn-primary inline-flex items-center gap-2 px-4 py-2 text-xs font-semibold"
            >
              {submitting ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
              <span>Run Tests &amp; AI Review</span>
            </button>
          </div>
        </div>

        {/* Problem Statement or Custom Inputs */}
        {selectedSlug === "__custom__" ? (
          <div className="mt-4 grid gap-3 sm:grid-cols-2">
            <input
              value={customTitle}
              onChange={(e) => setCustomTitle(e.target.value)}
              placeholder="Problem title"
              className="input-field text-xs"
            />
            <input
              value={customStatement}
              onChange={(e) => setCustomStatement(e.target.value)}
              placeholder="Problem statement / goal"
              className="input-field text-xs"
            />
            <textarea
              rows={2}
              value={customInput}
              onChange={(e) => setCustomInput(e.target.value)}
              placeholder="Optional stdin test input"
              className="input-field font-mono text-xs"
            />
            <textarea
              rows={2}
              value={customExpected}
              onChange={(e) => setCustomExpected(e.target.value)}
              placeholder="Optional expected stdout"
              className="input-field font-mono text-xs"
            />
          </div>
        ) : currentProblem ? (
          <div className="mt-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/60 p-4 text-xs">
            <div className="flex flex-wrap items-center gap-2 font-mono text-[11px]">
              <span className="rounded bg-[#35D6C0]/15 px-2 py-0.5 text-[#35D6C0]">
                {currentProblem.topic}
              </span>
              <span className="text-[var(--text-secondary)]">
                {currentProblem.test_cases.length} predefined test cases
              </span>
            </div>
            <p className="mt-2 leading-relaxed text-[var(--text-secondary)]">
              {currentProblem.problem_statement}
            </p>
          </div>
        ) : null}

        {errorMsg && (
          <div className="mt-3 rounded-xl border border-red-500/40 bg-red-500/10 px-4 py-2 text-xs text-red-400">
            {errorMsg}
          </div>
        )}
      </section>

      {/* Split Workspace: Monaco Editor + Results / Review Panel */}
      <div className="grid gap-6 xl:grid-cols-12">
        {/* Left: Monaco Editor */}
        <section className="aurora-card overflow-hidden p-4 xl:col-span-6">
          <div className="mb-3 flex items-center justify-between">
            <div className="flex items-center gap-2 font-mono text-xs">
              <Code2 className="h-4 w-4 text-[#35D6C0]" />
              <span>{language === "python" ? "solution.py" : "solution.c"}</span>
            </div>
            <span className="font-mono text-[11px] text-[var(--text-secondary)]">
              Isolated Sandbox · 3s timeout
            </span>
          </div>
          <div className="overflow-hidden rounded-xl border border-[var(--border-subtle)]">
            <Editor
              height="480px"
              language={language === "python" ? "python" : "c"}
              theme={theme === "dark" ? "vs-dark" : "light"}
              value={code}
              onChange={(val) => setCode(val || "")}
              options={{
                minimap: { enabled: false },
                fontSize: 13,
                fontFamily: "JetBrains Mono, monospace",
                scrollBeyondLastLine: false,
                automaticLayout: true,
                tabSize: 4,
              }}
            />
          </div>
        </section>

        {/* Right: Test Cases, AI Review, History */}
        <section className="aurora-card flex flex-col p-5 xl:col-span-6">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--border-subtle)] pb-3">
            <div className="flex gap-1.5">
              {[
                { key: "tests", label: "Test Results", icon: Terminal },
                { key: "review", label: "AI Code Review", icon: Sparkles },
                { key: "history", label: `History (${history.length})`, icon: History },
              ].map((t) => (
                <button
                  key={t.key}
                  onClick={() => setActiveTab(t.key as "tests" | "review" | "history")}
                  className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs font-semibold ${
                    activeTab === t.key
                      ? "bg-[#7865F5] text-white"
                      : "bg-[var(--bg-elevated)] text-[var(--text-secondary)]"
                  }`}
                >
                  <t.icon className="h-3.5 w-3.5" />
                  <span>{t.label}</span>
                </button>
              ))}
            </div>

            {activeSubmission && (
              <span
                className={`rounded-lg px-2.5 py-1 font-mono text-xs font-semibold ${
                  activeSubmission.status === "passed"
                    ? "bg-[#35D6C0]/15 text-[#35D6C0]"
                    : "bg-[#FFB86B]/15 text-[#FFB86B]"
                }`}
              >
                {activeSubmission.passed_cases}/{activeSubmission.total_cases} passed ·{" "}
                {activeSubmission.execution_time_ms}ms
              </span>
            )}
          </div>

          <div className="mt-4 max-h-[470px] flex-1 overflow-y-auto pr-1">
            {activeTab === "tests" && (
              <div className="space-y-3">
                {!activeSubmission ? (
                  <p className="py-12 text-center text-xs text-[var(--text-secondary)]">
                    Submit code to run isolated sandbox test cases.
                  </p>
                ) : (
                  <>
                    {activeSubmission.stderr && (
                      <div className="rounded-xl border border-[#FFB86B]/40 bg-[#FFB86B]/10 p-3 font-mono text-xs text-[#FFB86B]">
                        <div className="font-bold">Stderr / Compiler Output:</div>
                        <pre className="mt-1 whitespace-pre-wrap">{activeSubmission.stderr}</pre>
                      </div>
                    )}
                    {activeSubmission.test_results.map((tr) => (
                      <div
                        key={tr.id}
                        className={`rounded-xl border p-3 text-xs ${
                          tr.passed
                            ? "border-[#35D6C0]/40 bg-[#35D6C0]/5"
                            : "border-red-500/40 bg-red-500/5"
                        }`}
                      >
                        <div className="flex items-center justify-between font-mono">
                          <span className="flex items-center gap-1.5 font-semibold">
                            {tr.passed ? (
                              <CheckCircle2 className="h-4 w-4 text-[#35D6C0]" />
                            ) : (
                              <XCircle className="h-4 w-4 text-red-400" />
                            )}
                            {tr.case_name}
                          </span>
                          <span className="text-[var(--text-secondary)]">{tr.execution_time_ms} ms</span>
                        </div>
                        <div className="mt-2 grid gap-2 font-mono text-[11px] sm:grid-cols-2">
                          <div className="rounded bg-[var(--bg-surface)] p-2">
                            <div className="text-[var(--text-secondary)]">Expected:</div>
                            <pre className="whitespace-pre-wrap">{tr.expected_output || "(none)"}</pre>
                          </div>
                          <div className="rounded bg-[var(--bg-surface)] p-2">
                            <div className="text-[var(--text-secondary)]">Actual Stdout:</div>
                            <pre className="whitespace-pre-wrap">{tr.actual_output || "(empty)"}</pre>
                          </div>
                        </div>
                        {tr.error_message && (
                          <div className="mt-1.5 text-[11px] text-[#FFB86B]">{tr.error_message}</div>
                        )}
                      </div>
                    ))}
                  </>
                )}
              </div>
            )}

            {activeTab === "review" && (
              <div className="space-y-4 text-xs">
                {!review ? (
                  <p className="py-12 text-center text-[var(--text-secondary)]">
                    Submit your Python or C code to receive structured AI review feedback.
                  </p>
                ) : (
                  <>
                    <div className="rounded-xl border border-[#7865F5]/30 bg-[#7865F5]/10 p-4">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <span className="font-mono font-bold text-[#35D6C0]">
                          {review.correctness_verdict}
                        </span>
                        <span className="rounded-lg bg-[var(--bg-surface)] px-2.5 py-1 font-mono font-bold">
                          Score: {review.score}/100 ({review.generated_via})
                        </span>
                      </div>
                      <p className="mt-2 leading-relaxed text-[var(--text-secondary)]">
                        {review.overall_evaluation}
                      </p>
                      <div className="mt-3 flex flex-wrap gap-2 font-mono text-[11px]">
                        <span className="rounded bg-[var(--bg-surface)] px-2.5 py-1">
                          Time: {review.time_complexity}
                        </span>
                        <span className="rounded bg-[var(--bg-surface)] px-2.5 py-1">
                          Space: {review.space_complexity}
                        </span>
                      </div>
                    </div>

                    {review.bugs.length > 0 && (
                      <div className="rounded-xl border border-[#FFB86B]/30 bg-[#FFB86B]/10 p-3.5">
                        <div className="flex items-center gap-1.5 font-semibold text-[#FFB86B]">
                          <AlertTriangle className="h-4 w-4" /> Bugs &amp; Failures
                        </div>
                        <ul className="mt-2 space-y-1 text-[var(--text-secondary)]">
                          {review.bugs.map((b, i) => (
                            <li key={i}>• {b}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {review.error_explanation && (
                      <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/50 p-3.5">
                        <div className="font-semibold">Error &amp; Behavior Explanation</div>
                        <p className="mt-1 text-[var(--text-secondary)]">{review.error_explanation}</p>
                      </div>
                    )}

                    <div className="grid gap-3 sm:grid-cols-2">
                      <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/40 p-3">
                        <div className="font-semibold text-[#35D6C0]">Language Practices</div>
                        <ul className="mt-1.5 space-y-1 text-[var(--text-secondary)]">
                          {review.language_practices.map((lp, i) => (
                            <li key={i}>• {lp}</li>
                          ))}
                        </ul>
                      </div>
                      <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/40 p-3">
                        <div className="font-semibold text-[#7865F5]">Optimizations &amp; Edge Cases</div>
                        <ul className="mt-1.5 space-y-1 text-[var(--text-secondary)]">
                          {review.optimization_suggestions.map((op, i) => (
                            <li key={i}>• {op}</li>
                          ))}
                          {review.edge_cases.map((ec, i) => (
                            <li key={`ec-${i}`}>• Edge: {ec}</li>
                          ))}
                        </ul>
                      </div>
                    </div>

                    {review.optimized_solution && (
                      <div className="rounded-xl border border-[var(--border-subtle)] bg-[#0b1020] p-3">
                        <div className="mb-2 flex items-center justify-between text-slate-300">
                          <span className="font-mono text-[11px]">Optimized Reference Solution</span>
                          <button
                            onClick={() => {
                              navigator.clipboard.writeText(review.optimized_solution);
                              setCopiedOpt(true);
                              setTimeout(() => setCopiedOpt(false), 1500);
                            }}
                            className="inline-flex items-center gap-1 rounded bg-slate-800 px-2 py-0.5 text-[11px]"
                          >
                            <Copy className="h-3 w-3" /> {copiedOpt ? "Copied" : "Copy"}
                          </button>
                        </div>
                        <pre className="max-h-44 overflow-auto font-mono text-[11px] text-slate-100">
                          {review.optimized_solution}
                        </pre>
                      </div>
                    )}

                    {review.recommended_followup?.title && (
                      <div className="rounded-xl border border-[#35D6C0]/30 bg-[#35D6C0]/10 p-3">
                        <div className="font-mono text-[10px] uppercase text-[#35D6C0]">
                          Recommended Follow-Up Problem
                        </div>
                        <div className="mt-1 font-semibold">
                          {review.recommended_followup.title} ({review.recommended_followup.difficulty})
                        </div>
                        <p className="mt-0.5 text-[var(--text-secondary)]">
                          {review.recommended_followup.reason}
                        </p>
                      </div>
                    )}
                  </>
                )}
              </div>
            )}

            {activeTab === "history" && (
              <div className="space-y-2.5">
                {history.length === 0 ? (
                  <p className="py-12 text-center text-xs text-[var(--text-secondary)]">
                    No code submissions yet.
                  </p>
                ) : (
                  history.map((sub) => (
                    <button
                      key={sub.id}
                      onClick={() => loadSubmissionIntoEditor(sub)}
                      className="flex w-full items-center justify-between rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/45 p-3 text-left text-xs transition hover:border-[#7865F5]"
                    >
                      <div>
                        <div className="font-semibold">{sub.problem_title}</div>
                        <div className="mt-0.5 flex items-center gap-2 font-mono text-[10px] text-[var(--text-secondary)]">
                          <span className="uppercase text-[#35D6C0]">{sub.language}</span>
                          <span>
                            {sub.passed_cases}/{sub.total_cases} passed
                          </span>
                          <span className="inline-flex items-center gap-1">
                            <Clock className="h-3 w-3" />
                            {new Date(sub.created_at).toLocaleString()}
                          </span>
                        </div>
                      </div>
                      <span
                        className={`rounded px-2 py-0.5 font-mono text-[10px] ${
                          sub.status === "passed"
                            ? "bg-[#35D6C0]/15 text-[#35D6C0]"
                            : "bg-[#FFB86B]/15 text-[#FFB86B]"
                        }`}
                      >
                        {sub.status}
                      </span>
                    </button>
                  ))
                )}
              </div>
            )}
          </div>
        </section>
      </div>
    </div>
  );
}
