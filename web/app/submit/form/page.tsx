"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import { api, type Assignment, type Submission } from "@/shared/api";

function SubmitFormContent() {
  const searchParams = useSearchParams();
  const code = (searchParams.get("code") || "").toUpperCase();
  const [assignment, setAssignment] = useState<Assignment | null>(null);
  const [studentName, setStudentName] = useState("");
  const [studentEmail, setStudentEmail] = useState("");
  const [text, setText] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [mode, setMode] = useState<"text" | "pdf">("text");
  const [result, setResult] = useState<Submission | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!code) {
      setError("Missing assignment code");
      return;
    }
    api.getAssignmentByCode(code).then(setAssignment).catch(() => setError("Invalid assignment code"));
  }, [code]);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!code) return;
    setLoading(true);
    setError("");
    try {
      let res: Submission;
      if (mode === "pdf" && file) {
        const form = new FormData();
        form.append("student_name", studentName);
        form.append("student_email", studentEmail);
        form.append("file", file);
        res = await api.submitPdf(code, form);
      } else {
        res = await api.submitText(code, {
          student_name: studentName,
          student_email: studentEmail,
          text,
        });
      }
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Submission failed");
    } finally {
      setLoading(false);
    }
  }

  if (!code || (error && !assignment)) {
    return (
      <div className="flex min-h-screen items-center justify-center px-6">
        <div className="card text-center">
          <p className="text-red-400">{error || "Missing assignment code"}</p>
          <Link href="/submit" className="btn-secondary mt-4 inline-block">Try another code</Link>
        </div>
      </div>
    );
  }

  if (result) {
    return (
      <div className="flex min-h-screen items-center justify-center px-6">
        <div className="card w-full max-w-lg text-center">
          <div className="badge mb-4">Submitted</div>
          <h1 className="text-2xl font-bold">Thank you, {result.student_name}</h1>
          <p className="mt-2 text-slate-400">Your work was received and analyzed.</p>
          <div className="mt-6 rounded-xl bg-ink p-4">
            <p className="text-xs uppercase text-slate-500">AI detection score</p>
            <p className="text-4xl font-bold text-accent">{result.ai_score}%</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-2xl px-6 py-12">
      <Link href="/submit" className="text-sm text-slate-400 hover:text-white">← Change code</Link>
      {assignment && (
        <>
          <h1 className="mt-4 text-3xl font-bold">{assignment.title}</h1>
          {assignment.description && <p className="mt-2 text-slate-400">{assignment.description}</p>}
        </>
      )}
      <form onSubmit={handleSubmit} className="card mt-8 space-y-4">
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="label">Your name</label>
            <input className="input" value={studentName} onChange={(e) => setStudentName(e.target.value)} required />
          </div>
          <div>
            <label className="label">Email (optional)</label>
            <input className="input" type="email" value={studentEmail} onChange={(e) => setStudentEmail(e.target.value)} />
          </div>
        </div>
        <div className="flex gap-2">
          <button type="button" className={mode === "text" ? "btn-primary text-sm" : "btn-secondary text-sm"} onClick={() => setMode("text")}>Paste text</button>
          <button type="button" className={mode === "pdf" ? "btn-primary text-sm" : "btn-secondary text-sm"} onClick={() => setMode("pdf")}>Upload PDF</button>
        </div>
        {mode === "text" ? (
          <textarea className="input min-h-[200px]" value={text} onChange={(e) => setText(e.target.value)} required={mode === "text"} minLength={20} placeholder="Paste your essay…" />
        ) : (
          <input className="input" type="file" accept=".pdf" onChange={(e) => setFile(e.target.files?.[0] || null)} required={mode === "pdf"} />
        )}
        {error && <p className="text-sm text-red-400">{error}</p>}
        <button type="submit" className="btn-primary w-full" disabled={loading || !assignment}>
          {loading ? "Analyzing & submitting…" : "Submit assignment"}
        </button>
      </form>
    </div>
  );
}

export default function SubmitFormPage() {
  return (
    <Suspense fallback={<div className="flex min-h-screen items-center justify-center text-slate-400">Loading…</div>}>
      <SubmitFormContent />
    </Suspense>
  );
}
