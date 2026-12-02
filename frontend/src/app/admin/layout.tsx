"use client";

import { useEffect, useState } from "react";
import { usePathname, useRouter } from "next/navigation";
import { Loader2 } from "lucide-react";

import { AdminShell } from "@/components/admin-shell";
import {
  getAdminProfile,
  getAdminToken,
  type AdminProfile,
} from "@/lib/api";

export default function AdminLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const pathname = usePathname();
  const router = useRouter();
  const [profile, setProfile] = useState<AdminProfile | null>(null);
  const [checking, setChecking] = useState(true);

  useEffect(() => {
    if (pathname === "/admin/login") {
      return;
    }
    const token = getAdminToken();
    if (!token) {
      router.replace("/admin/login");
      queueMicrotask(() => setChecking(false));
      return;
    }
    getAdminProfile()
      .then(setProfile)
      .catch(() => router.replace("/admin/login"))
      .finally(() => setChecking(false));
  }, [pathname, router]);

  if (pathname === "/admin/login") return <>{children}</>;
  if (checking) {
    return (
      <div className="flex min-h-screen items-center justify-center gap-2 text-muted-foreground">
        <Loader2 className="animate-spin" />
        Checking admin session...
      </div>
    );
  }
  if (!profile) return null;
  return <AdminShell profile={profile}>{children}</AdminShell>;
}
