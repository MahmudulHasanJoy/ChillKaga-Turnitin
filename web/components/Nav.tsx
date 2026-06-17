import Link from "next/link";

const links = [
  { href: "/tools", label: "Tools" },
  { href: "/dashboard", label: "Dashboard" },
  { href: "/submit", label: "Submit" },
];

export default function Nav() {
  return (
    <nav className="mx-auto flex max-w-5xl items-center justify-between px-6 py-6">
      <Link href="/" className="text-xl font-bold">
        Chill<span className="text-accent">Kaga</span>
      </Link>
      <div className="flex flex-wrap items-center gap-2 sm:gap-3">
        {links.map((l) => (
          <Link key={l.href} href={l.href} className="btn-secondary px-3 py-2 text-sm">
            {l.label}
          </Link>
        ))}
        <Link href="/login" className="btn-secondary px-3 py-2 text-sm">Sign in</Link>
        <Link href="/register" className="btn-primary px-3 py-2 text-sm">Get started</Link>
      </div>
    </nav>
  );
}
