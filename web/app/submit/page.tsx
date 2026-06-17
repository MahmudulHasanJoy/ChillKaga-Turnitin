"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

export default function SubmitLandingPage() {
  const router = useRouter();
  const [code, setCode] = useState("");

  function go(e: React.FormEvent) {
    e.preventDefault();
    if (code.trim()) router.push(`/submit/form?code=${code.trim().toUpperCase()}`);
  }

  return (
    <div className="flex min-h-screen items-center justify-center px-6">
      <div className="card w-full max-w-md text-center">
        <Link href="/" className="text-lg font-bold">
          Chill<span className="text-accent">Kaga</span>
        </Link>
        <h1 className="mt-6 text-2xl font-bold">Submit your work</h1>
        <p className="mt-2 text-sm text-slate-400">Enter the assignment code from your instructor</p>
        <form onSubmit={go} className="mt-8">
          <input
            className="input text-center font-mono text-lg uppercase tracking-widest"
            value={code}
            onChange={(e) => setCode(e.target.value)}
            placeholder="ABC12345"
            required
          />
          <button type="submit" className="btn-primary mt-4 w-full">Continue</button>
        </form>
      </div>
    </div>
  );
}
