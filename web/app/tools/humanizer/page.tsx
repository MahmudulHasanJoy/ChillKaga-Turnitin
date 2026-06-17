"use client";

import Link from "next/link";
import { useState } from "react";
import Nav from "@/components/Nav";
import { api, type HumanizeResult } from "@/shared/api";

export default function HumanizerPage() {
  const [text, setText] = useState("");
  const [pSyn, setPSyn] = useState(0.2);
  const [pTrans, setPTrans] = useState(0.2);
  const [result, setResult] = useState<HumanizeResult | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleHumanize(e: React.FormEvent) {
    e.preventDefault();
    if (!text.trim()) return;
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const res = await api.humanize({ text, p_syn: pSyn, p_trans: pTrans });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Humanization failed");
    } finally {
      setLoading(false);
    }
  }

  function downloadTxt() {
    if (!result) return;
    const blob = new Blob([result.humanized_text], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "chillkaga_humanized.txt";
    a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <div className="min-h-screen">
      <Nav />
      <main className="mx-auto max-w-3xl px-6 pb-20">
        <Link href="/tools" className="text-sm text-slate-400 hover:text-white">← All tools</Link>
        <h1 className="mt-4 text-3xl font-bold">Text Humanizer</h1>
        <p className="mt-2 text-slate-400">
          Citations like (Smith et al., 2020) are protected automatically.
        </p>

        <form onSubmit={handleHumanize} className="card mt-8 space-y-5">
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="label">Synonym intensity ({pSyn.toFixed(2)})</label>
              <input type="range" min={0} max={1} step={0.05} value={pSyn} onChange={(e) => setPSyn(parseFloat(e.target.value))} className="w-full accent-teal-400" />
            </div>
            <div>
              <label className="label">Transition frequency ({pTrans.toFixed(2)})</label>
              <input type="range" min={0} max={1} step={0.05} value={pTrans} onChange={(e) => setPTrans(parseFloat(e.target.value))} className="w-full accent-teal-400" />
            </div>
          </div>
          <div>
            <label className="label">Input text</label>
            <textarea
              className="input min-h-[180px]"
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder="Paste AI-generated text here…"
              required
            />
          </div>
          {error && <p className="text-sm text-red-400">{error}</p>}
          <button type="submit" className="btn-primary w-full" disabled={loading}>
            {loading ? "Humanizing… (first run may load the model)" : "Humanize text"}
          </button>
        </form>

        {result && (
          <div className="card mt-6 space-y-4">
            <h2 className="font-semibold">Result</h2>
            <textarea className="input min-h-[200px]" readOnly value={result.humanized_text} />
            <div className="grid grid-cols-2 gap-3 text-sm sm:grid-cols-4">
              <div className="rounded-lg bg-ink p-3"><p className="text-slate-500">Words added</p><p className="font-bold">{result.words_added}</p></div>
              <div className="rounded-lg bg-ink p-3"><p className="text-slate-500">Sentences added</p><p className="font-bold">{result.sentences_added}</p></div>
              <div className="rounded-lg bg-ink p-3"><p className="text-slate-500">Final words</p><p className="font-bold">{result.new_word_count}</p></div>
              <div className="rounded-lg bg-ink p-3"><p className="text-slate-500">Final sentences</p><p className="font-bold">{result.new_sentence_count}</p></div>
            </div>
            <button type="button" onClick={downloadTxt} className="btn-secondary w-full">Download .txt</button>
          </div>
        )}
      </main>
    </div>
  );
}
