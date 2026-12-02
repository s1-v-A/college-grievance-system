"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { AlertCircle, Loader2 } from "lucide-react";

import { GrievanceForm } from "@/components/grievance-form";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { getPublicDepartment, type PublicDepartment } from "@/lib/api";

export default function DepartmentGrievancePage() {
  const params = useParams<{ token: string }>();
  const [department, setDepartment] = useState<PublicDepartment | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = Array.isArray(params.token) ? params.token[0] : params.token;
    if (!token) return;
    getPublicDepartment(token)
      .then(setDepartment)
      .catch((cause) =>
        setError(cause instanceof Error ? cause.message : "Department not found."),
      )
      .finally(() => setLoading(false));
  }, [params.token]);

  return (
    <main className="flex-1 bg-muted/30">
      <div className="mx-auto max-w-3xl px-4 py-10">
        {loading && (
          <div className="flex items-center justify-center gap-2 py-20 text-muted-foreground">
            <Loader2 className="animate-spin" />
            Loading department...
          </div>
        )}
        {error && (
          <Alert variant="destructive">
            <AlertCircle />
            <AlertTitle>Invalid department link</AlertTitle>
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}
        {department && <GrievanceForm fixedDepartment={department} />}
      </div>
    </main>
  );
}
