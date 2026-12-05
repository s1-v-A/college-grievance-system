"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { AlertCircle, Loader2, QrCode } from "lucide-react";

import { getAdminTickets, type AdminTicket } from "@/lib/api";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export default function AdminDashboardPage() {
  const [tickets, setTickets] = useState<AdminTicket[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    getAdminTickets()
      .then(setTickets)
      .catch((cause) =>
        setError(cause instanceof Error ? cause.message : "Could not load tickets."),
      )
      .finally(() => setLoading(false));
  }, []);

  const counts = {
    total: tickets.length,
    submitted: tickets.filter((ticket) => ticket.status === "Submitted").length,
    review: tickets.filter((ticket) => ticket.status === "Under Review").length,
    resolved: tickets.filter(
      (ticket) => ticket.status === "Resolved" || ticket.status === "Closed",
    ).length,
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Dashboard</h1>
        <p className="text-sm text-muted-foreground">
          Overview of recent grievance activity.
        </p>
        <Button asChild className="mt-4">
          <Link href="/admin/grievance-qr">
            <QrCode />
            Grievance QR
          </Link>
        </Button>
      </div>
      {loading && (
        <div className="flex items-center gap-2 text-muted-foreground">
          <Loader2 className="animate-spin" />
          Loading dashboard...
        </div>
      )}
      {error && (
        <Alert variant="destructive">
          <AlertCircle />
          <AlertTitle>Could not load dashboard</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}
      {!loading && !error && (
        <>
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            {[
              ["Total tickets", counts.total],
              ["Submitted", counts.submitted],
              ["Under review", counts.review],
              ["Resolved / closed", counts.resolved],
            ].map(([label, value]) => (
              <Card key={String(label)}>
                <CardHeader>
                  <CardTitle className="text-sm text-muted-foreground">
                    {label}
                  </CardTitle>
                </CardHeader>
                <CardContent className="text-3xl font-semibold">
                  {value}
                </CardContent>
              </Card>
            ))}
          </div>
          <Card>
            <CardHeader className="flex-row items-center justify-between">
              <CardTitle>Recent tickets</CardTitle>
              <Button asChild variant="outline" size="sm">
                <Link href="/admin/tickets">View all</Link>
              </Button>
            </CardHeader>
            <CardContent className="space-y-2">
              {tickets.length === 0 ? (
                <p className="text-sm text-muted-foreground">No tickets found.</p>
              ) : (
                tickets.slice(0, 8).map((ticket) => (
                  <Link
                    key={ticket.id}
                    href={`/admin/tickets/${ticket.id}`}
                    className="flex items-center justify-between rounded-lg border p-3 hover:bg-muted"
                  >
                    <div>
                      <p className="font-medium">{ticket.ticket_number}</p>
                      <p className="text-sm text-muted-foreground">
                        {ticket.department_name} - {ticket.category}
                      </p>
                    </div>
                    <Badge>{ticket.status}</Badge>
                  </Link>
                ))
              )}
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
}
