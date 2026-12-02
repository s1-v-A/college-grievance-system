"use client";

import { Suspense } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { CheckCircle2 } from "lucide-react";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

function SuccessContent() {
  const searchParams = useSearchParams();
  const ticket = searchParams.get("ticket") || "";
  const department = searchParams.get("department") || "";

  return (
    <Card>
      <CardHeader>
        <CheckCircle2 className="mb-2 size-8 text-emerald-600" />
        <CardTitle>Grievance submitted</CardTitle>
        <CardDescription>
          Your request was submitted successfully{department ? ` to ${department}` : ""}.
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-5">
        {ticket && (
          <div className="rounded-lg border bg-muted/40 p-4">
            <p className="text-sm text-muted-foreground">Ticket/reference number</p>
            <p className="mt-1 font-mono text-lg font-semibold">{ticket}</p>
          </div>
        )}
        <div className="flex flex-wrap gap-3">
          <Button asChild>
            <Link href={`/track?ticket=${encodeURIComponent(ticket)}`}>
              Track this ticket
            </Link>
          </Button>
          <Button asChild variant="outline">
            <Link href="/grievance">Submit another</Link>
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}

export default function SubmissionSuccessPage() {
  return (
    <main className="flex-1 bg-muted/30">
      <div className="mx-auto max-w-xl px-4 py-16">
        <Suspense fallback={<p>Loading confirmation...</p>}>
          <SuccessContent />
        </Suspense>
      </div>
    </main>
  );
}
