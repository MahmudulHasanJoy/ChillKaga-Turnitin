"use client";

import Link from "next/link";
import { useRef, useState } from "react";
import Nav from "@/components/Nav";
import { api, type PdfDetectResult } from "@/shared/api";

const COLORS: Record<string, string> = {
  "AI-generated": "#f87171",
  "AI-generated & AI-refined": "#fb923c",
  "Human-written & AI-refined": "#60a5fa",
  "Human-written": "#4ade80",
};

function scoreColor(score: number) {
  if (score >= 60) return "text-red-400";
  if (score >= 30) return "text-amber-400";
  return "text-emerald-400";
}

export default function PdfDetectionPage() {
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<PdfDetectResult | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [downloading, setDownloading] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  async function handleAnalyze(e: React.FormEvent) {
    e.preventDefault();
    if (!file) return;
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const res = await api.analyzePdf(file);
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Analysis failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleDownload() {
    if (!file) return;
    setDownloading(true);
    setError("");
    try {
      const blob = await api.downloadAnnotatedPdf(file);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "chillkaga_annotated.pdf";
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Download failed");
    } finally {
      setDownloading(false);
    }
  }

  return (
    <div className="min-h-screen">
      <Nav />
      <main className="mx-auto max-w-3xl px-6 pb-20">
        <Link href="/tools" className="text-sm text-slate-400 hover:text-white">← All tools</Link>
        <h1 className="mt-4 text-3xl font-bold">PDF AI Detection</h1>
        <p className="mt-2 text-slate-400">
          Sentence-level classification with color-coded annotated PDF export. Requires selectable text (not scanned images).
        </p>

        <form onSubmit={handleAnalyze} className="card mt-8 space-y-4">
          <div>
            <label className="label">PDF document</label>
            <input
              ref={inputRef}
              type="file"
              accept=".pdf"
              className="input"
              onChange={(e) => {
                setFile(e.target.files?.[0] || null);
                setResult(null);
              }}
              required
            />
          </div>
          {error && <p className="text-sm text-red-400">{error}</p>}
          <button type="submit" className="btn-primary w-full" disabled={loading || !file}>
            {loading ? "Analyzing… (first run may load the model)" : "Analyze PDF"}
          </button>
        </form>

        {result && (
          <div className="card mt-6 space-y-6">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <p className="text-xs uppercase text-slate-500">Overall AI score</p>
                <p className={`text-4xl font-bold ${scoreColor(result.ai_score)}`}>{result.ai_score}%</p>
              </div>
              <div className="text-right text-sm text-slate-400">
                <p>{result.sentence_count} sentences</p>
                <p>{result.word_count} words</p>
              </div>
            </div>

            <div>
              <p className="mb-3 text-sm font-semibold uppercase text-slate-500">Distribution</p>
              <div className="space-y-3">
                {Object.entries(result.percentages)
                  .sort(([, a], [, b]) => b - a)
                  .map(([label, pct]) => (
                    <div key={label}>
                      <div className="mb-1 flex justify-between text-sm">
                        <span>{label}</span>
                        <span>{pct.toFixed(1)}%</span>
                      </div>
                      <div className="h-2 overflow-hidden rounded-full bg-ink">
                        <div
                          className="h-full rounded-full transition-all"
                          style={{ width: `${pct}%`, backgroundColor: COLORS[label] || "#94a3b8" }}
                        />
                      </div>
                    </div>
                  ))}
              </div>
            </div>

            <div className="rounded-lg bg-ink p-4 text-sm">
              <p className="mb-2 text-xs font-semibold uppercase text-slate-500">Legend (annotated PDF)</p>
              <ul className="space-y-1 text-slate-400">
                <li><span className="text-red-400">●</span> Red — AI-generated</li>
                <li><span className="text-orange-400">●</span> Orange — AI-generated & AI-refined</li>
                <li><span className="text-blue-400">●</span> Blue — Human-written & AI-refined</li>
                <li>Green human-written text is not highlighted</li>
              </ul>
            </div>

            <button type="button" onClick={handleDownload} className="btn-primary w-full" disabled={downloading}>
              {downloading ? "Generating PDF…" : "Download annotated PDF"}
            </button>

            <details className="text-sm">
              <summary className="cursor-pointer text-accent">View extracted text preview</summary>
              <pre className="mt-3 max-h-48 overflow-auto whitespace-pre-wrap rounded-lg bg-ink p-3 text-slate-400">{result.extracted_preview}</pre>
            </details>
          </div>
        )}
      </main>
    </div>
  );
}
