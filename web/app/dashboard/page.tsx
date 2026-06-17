"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { api, type Assignment } from "@/shared/api";
import { clearSession, getToken, getUser } from "@/shared/auth";

export default function DashboardPage() {
  const router = useRouter();
  const [assignments, setAssignments] = useState<Assignment[]>([]);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const user = getUser();

  useEffect(() => {
    const token = getToken();
    if (!token) {
      router.replace("/login");
      return;
    }
    api.listAssignments(token)
      .then(setAssignments)
      .catch(() => router.replace("/login"))
      .finally(() => setLoading(false));
  }, [router]);

  async function createAssignment(e: React.FormEvent) {
    e.preventDefault();
    const token = getToken();
    if (!token) return;
    setError("");
    try {
      const a = await api.createAssignment(token, { title, description });
      setAssignments((prev) => [a, ...prev]);
      setTitle("");
      setDescription("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create");
    }
  }

  function logout() {
    clearSession();
    router.push("/");
  }

  if (loading) {
    return <div className="flex min-h-screen items-center justify-center text-slate-400">Loading…</div>;
  }

  return (
    <div className="min-h-screen">
      <nav className="border-b border-slate-800">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-6 py-4">
          <Link href="/" className="text-lg font-bold">
            Chill<span className="text-accent">Kaga</span>
          </Link>
          <div className="flex items-center gap-4 text-sm">
            <span className="text-slate-400">{user?.name}</span>
            <button onClick={logout} className="text-slate-400 hover:text-white">Logout</button>
          </div>
        </div>
      </nav>

      <main className="mx-auto max-w-5xl px-6 py-10">
        <h1 className="text-3xl font-bold">Instructor dashboard</h1>
        <p className="mt-2 text-slate-400">Create assignments and share the access code with students.</p>

        <div className="mt-10 grid gap-8 lg:grid-cols-2">
          <form onSubmit={createAssignment} className="card space-y-4">
            <h2 className="font-semibold">New assignment</h2>
            <div>
              <label className="label">Title</label>
              <input className="input" value={title} onChange={(e) => setTitle(e.target.value)} required placeholder="Essay 1 — Research Methods" />
            </div>
            <div>
              <label className="label">Description</label>
              <textarea className="input min-h-[100px]" value={description} onChange={(e) => setDescription(e.target.value)} placeholder="Instructions for students…" />
            </div>
            {error && <p className="text-sm text-red-400">{error}</p>}
            <button type="submit" className="btn-primary">Create assignment</button>
          </form>

          <div className="space-y-4">
            <h2 className="font-semibold">Your assignments</h2>
            {assignments.length === 0 ? (
              <p className="text-sm text-slate-500">No assignments yet. Create one to get a student submit link.</p>
            ) : (
              assignments.map((a) => (
                <Link key={a.id} href={`/dashboard/assignment?id=${a.id}`} className="card block transition hover:border-accent/40">
                  <div className="flex items-start justify-between gap-4">
                    <div>
                      <h3 className="font-semibold text-white">{a.title}</h3>
                      {a.description && <p className="mt-1 text-sm text-slate-400 line-clamp-2">{a.description}</p>}
                    </div>
                    <span className="shrink-0 rounded-lg bg-accent/15 px-2 py-1 font-mono text-sm text-violet-300">{a.access_code}</span>
                  </div>
                  <p className="mt-3 text-xs text-slate-500">{a.submission_count} submission{a.submission_count !== 1 ? "s" : ""}</p>
                </Link>
              ))
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
