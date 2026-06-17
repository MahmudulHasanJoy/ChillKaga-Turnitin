import Link from "next/link";
import Nav from "@/components/Nav";

export default function HomePage() {
  return (
    <div className="min-h-screen">
      <Nav />

      <main className="mx-auto max-w-5xl px-6 pb-20 pt-4 text-center">
        <div className="badge mb-6">Academic integrity, chill vibes</div>
        <h1 className="text-4xl font-bold tracking-tight sm:text-5xl">
          Detect AI. Catch plagiarism. Stay cool.
        </h1>
        <p className="mx-auto mt-5 max-w-2xl text-lg text-slate-400">
          One platform — instructor portal, student submissions, PDF AI detection, and text humanizer.
        </p>
        <div className="mt-10 flex flex-wrap justify-center gap-4">
          <Link href="/register" className="btn-primary">Instructor signup</Link>
          <Link href="/tools" className="btn-secondary">Open tools</Link>
          <Link href="/submit" className="btn-secondary">Student submit</Link>
        </div>

        <div className="mt-20 grid gap-6 text-left sm:grid-cols-2 lg:grid-cols-4">
          {[
            { t: "Instructor dashboard", d: "Assignments, submissions, AI + plagiarism scores.", href: "/dashboard" },
            { t: "PDF AI detection", d: "Upload PDFs, view breakdowns, download annotated exports.", href: "/tools/pdf-detection" },
            { t: "Text humanizer", d: "Rewrite AI text with citation protection.", href: "/tools/humanizer" },
            { t: "Plagiarism check", d: "Peer similarity on every assignment submission.", href: "/register" },
          ].map((f) => (
            <Link key={f.t} href={f.href} className="card block transition hover:border-accent/50">
              <h3 className="font-semibold text-white">{f.t}</h3>
              <p className="mt-2 text-sm text-slate-400">{f.d}</p>
            </Link>
          ))}
        </div>
      </main>
    </div>
  );
}
