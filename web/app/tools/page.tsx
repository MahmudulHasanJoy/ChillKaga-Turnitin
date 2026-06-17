import Link from "next/link";
import Nav from "@/components/Nav";

const tools = [
  {
    href: "/tools/pdf-detection",
    title: "PDF AI Detection",
    desc: "Upload a PDF for sentence-level AI analysis. View score breakdowns and download a color-coded annotated PDF.",
    icon: "🔍",
  },
  {
    href: "/tools/humanizer",
    title: "Text Humanizer",
    desc: "Rewrite AI-generated text with citation protection, synonym swaps, and academic transitions.",
    icon: "✍️",
  },
];

export default function ToolsPage() {
  return (
    <div className="min-h-screen">
      <Nav />
      <main className="mx-auto max-w-5xl px-6 pb-20">
        <div className="badge mb-4">Tools</div>
        <h1 className="text-3xl font-bold">ChillKaga tools</h1>
        <p className="mt-2 max-w-2xl text-slate-400">
          Standalone AI detection and humanizer — no assignment code needed. Everything runs through the same API as the instructor portal.
        </p>
        <div className="mt-10 grid gap-6 sm:grid-cols-2">
          {tools.map((t) => (
            <Link key={t.href} href={t.href} className="card block transition hover:border-accent/50">
              <span className="text-3xl">{t.icon}</span>
              <h2 className="mt-3 text-xl font-semibold">{t.title}</h2>
              <p className="mt-2 text-sm text-slate-400">{t.desc}</p>
              <span className="mt-4 inline-block text-sm text-accent">Open tool →</span>
            </Link>
          ))}
        </div>
      </main>
    </div>
  );
}
