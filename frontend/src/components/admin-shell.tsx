"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { Building2, LayoutDashboard, LogOut, Ticket } from "lucide-react";

import { clearAdminToken, type AdminProfile } from "@/lib/api";
import { Button } from "@/components/ui/button";

const navigation = [
  { href: "/admin", label: "Dashboard", icon: LayoutDashboard },
  { href: "/admin/tickets", label: "Tickets", icon: Ticket },
  { href: "/admin/departments", label: "Departments", icon: Building2 },
];

export function AdminShell({
  profile,
  children,
}: {
  profile: AdminProfile;
  children: React.ReactNode;
}) {
  const pathname = usePathname();
  const router = useRouter();

  function logout() {
    clearAdminToken();
    router.replace("/admin/login");
  }

  return (
    <div className="min-h-screen bg-muted/30">
      <aside className="fixed inset-y-0 left-0 z-40 hidden w-64 border-r bg-background md:block">
        <div className="flex h-16 items-center border-b px-5 font-semibold">
          Admin Console
        </div>
        <nav className="space-y-1 p-3">
          {navigation.map((item) => {
            const active =
              item.href === "/admin"
                ? pathname === "/admin"
                : pathname.startsWith(item.href);
            const Icon = item.icon;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition ${
                  active
                    ? "bg-primary text-primary-foreground"
                    : "text-muted-foreground hover:bg-muted hover:text-foreground"
                }`}
              >
                <Icon className="size-4" />
                {item.label}
              </Link>
            );
          })}
        </nav>
        <div className="absolute bottom-0 left-0 right-0 border-t p-3">
          <p className="mb-2 px-3 text-xs text-muted-foreground">
            {profile.name}
          </p>
          <Button variant="ghost" className="w-full justify-start" onClick={logout}>
            <LogOut />
            Sign out
          </Button>
        </div>
      </aside>

      <div className="md:pl-64">
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b bg-background px-4 md:px-8">
          <div className="flex items-center gap-3 md:hidden">
            {navigation.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className="rounded-md border px-2 py-1 text-xs"
              >
                {item.label}
              </Link>
            ))}
          </div>
          <p className="ml-auto hidden text-sm text-muted-foreground md:block">
            {profile.email}
          </p>
          <Button
            variant="ghost"
            size="sm"
            className="md:hidden"
            onClick={logout}
          >
            <LogOut />
            Sign out
          </Button>
        </header>
        <main className="p-4 md:p-8">{children}</main>
      </div>
    </div>
  );
}
