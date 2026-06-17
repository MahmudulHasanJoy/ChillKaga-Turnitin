"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import { api, type Assignment, type Submission } from "@/shared/api";
import { getToken } from "@/shared/auth";

function scoreColor(score: number, type: "ai" | "plag") {
  if (type === "plag") {
    if (score >= 40) return "text-red-400";
    if (score >= 25) return "text-amber-400";
    return "text-emerald-400";
  }
  if (score >= 60) return "text-red-400";
  if (score >= 30) return "text-amber-400";
  return "text-emerald-400";
}

type PlagiarismData = {
  matches?: { submission_id: number; student_name: string; similarity: number }[];
  flagged?: boolean;
};

function AssignmentDetailContent() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const idParam = searchParams.get("id") || "";
  const [assignment, setAssignment] = useState<Assignment | null>(null);
  const [submissions, setSubmissions] = useState<Submission[]>([]);
  const [expanded, setExpanded] = useState<number | null>(null);

  useEffect(() => {
    const token = getToken();
    if (!token) {
      router.replace("/login");
      return;
    }
    const numId = parseInt(idParam, 10);
    if (!numId) {
      router.replace("/dashboard");
      return;
    }
    Promise.all([
      api.getAssignment(token, numId),
      api.listSubmissions(token, numId),
    ]).then(([a, s]) => {
      setAssignment(a);
      setSubmissions(s);
    }).catch(() => router.replace("/dashboard"));
  }, [idParam, router]);

  if (!assignment) {
    return <div className="flex min-h-screen items-center justify-center text-slate-400">Loading…</div>;
  }

  const submitUrl = typeof window !== "undefined"
    ? `${window.location.origin}/submit/form?code=${assignment.access_code}`
    : `/submit/form?code=${assignment.access_code}`;

  return (
    <div className="min-h-screen">
      <nav className="border-b border-slate-800">
        <div className="mx-auto flex max-w-5xl items-center gap-4 px-6 py-4">
          <Link href="/dashboard" className="text-sm text-slate-400 hover:text-white">← Dashboard</Link>
        </div>
      </nav>
      <main className="mx-auto max-w-5xl px-6 py-10">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h1 className="text-3xl font-bold">{assignment.title}</h1>
            {assignment.description && <p className="mt-2 text-slate-400">{assignment.description}</p>}
          </div>
          <div className="card text-center">
            <p className="text-xs uppercase text-slate-500">Student code</p>
            <p className="mt-1 font-mono text-2xl font-bold text-accent">{assignment.access_code}</p>
          </div>
        </div>
        <div className="card mt-6">
          <p className="text-sm text-slate-400">Share this link with students:</p>
          <code className="mt-2 block break-all rounded-lg bg-ink p-3 text-sm text-accent">{submitUrl}</code>
        </div>
        <h2 className="mt-10 text-xl font-semibold">Submissions ({submissions.length})</h2>
        {submissions.length === 0 ? (
          <p className="mt-4 text-slate-500">No submissions yet.</p>
        ) : (
          <div className="mt-4 space-y-3">
            {submissions.map((s) => {
              let breakdown: Record<string, number> = {};
              let plagiarism: PlagiarismData = {};
              try {
                breakdown = JSON.parse(s.analysis_json).percentages || {};
                plagiarism = JSON.parse(s.plagiarism_json || "{}");
              } catch { /* ignore */ }
              return (
                <div key={s.id} className="card">
                  <div className="flex flex-wrap items-start justify-between gap-4">
                    <div>
                      <p className="font-semibold">{s.student_name}</p>
                      {s.student_email && <p className="text-sm text-slate-500">{s.student_email}</p>}
                      <p className="mt-1 text-xs text-slate-600">{new Date(s.created_at).toLocaleString()}</p>
                    </div>
                    <div className="flex gap-6">
                      <div className="text-right">
                        <p className="text-xs uppercase text-slate-500">AI score</p>
                        <p className={`text-2xl font-bold ${scoreColor(s.ai_score, "ai")}`}>{s.ai_score}%</p>
                      </div>
                      <div className="text-right">
                        <p className="text-xs uppercase text-slate-500">Plagiarism</p>
                        <p className={`text-2xl font-bold ${scoreColor(s.plagiarism_score, "plag")}`}>{s.plagiarism_score}%</p>
                      </div>
                    </div>
                  </div>
                  <p className="mt-3 text-sm text-slate-400">{s.content_preview}</p>
                  <button className="mt-3 text-sm text-accent hover:underline" onClick={() => setExpanded(expanded === s.id ? null : s.id)}>
                    {expanded === s.id ? "Hide details" : "View details"}
                  </button>
                  {expanded === s.id && (
                    <div className="mt-4 grid grid-cols-2 gap-2 text-sm sm:grid-cols-4">
                      {Object.entries(breakdown).map(([k, v]) => (
                        <div key={k} className="rounded-lg bg-ink p-2">
                          <p className="text-xs text-slate-500">{k}</p>
                          <p className="font-semibold">{v}%</p>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </main>
    </div>
  );
}

export default function AssignmentDetailPage() {
  return (
    <Suspense fallback={<div className="flex min-h-screen items-center justify-center text-slate-400">Loading…</div>}>
      <AssignmentDetailContent />
    </Suspense>
  );
}
