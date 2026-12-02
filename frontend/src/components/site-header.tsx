import Link from "next/link";

export function SiteHeader() {
  return (
    <header className="border-b bg-background">
      <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4">
        <Link href="/" className="font-semibold text-lg">
          College Grievance Support
        </Link>
        <nav className="flex items-center gap-5 text-sm">
          <Link href="/grievance" className="hover:text-primary">
            Submit grievance
          </Link>
          <Link href="/track" className="hover:text-primary">
            Track ticket
          </Link>
        </nav>
      </div>
    </header>
  );
}
