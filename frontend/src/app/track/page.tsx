"use client";

import { Suspense, useState } from "react";
import { useSearchParams } from "next/navigation";
import { AlertCircle, Loader2 } from "lucide-react";

import { trackTicket, type TrackingResponse } from "@/lib/api";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

function TrackContent() {
  const searchParams = useSearchParams();
  const initialTicket = searchParams.get("ticket") || "";
  const [ticketNumber, setTicketNumber] = useState(initialTicket);
  const [tracking, setTracking] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<TrackingResponse | null>(null);

  async function lookup(ticket = ticketNumber) {
    setError("");
    setResult(null);
    if (!ticket.trim()) {
      setError("Enter a ticket/reference number.");
      return;
    }
    setTracking(true);
    try {
      setResult(await trackTicket(ticket.trim()));
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not track ticket.");
    } finally {
      setTracking(false);
    }
  }

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Track a grievance</CardTitle>
          <CardDescription>
            Enter the ticket/reference number shown after submission.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form
            onSubmit={(event) => {
              event.preventDefault();
              void lookup();
            }}
            className="flex flex-col gap-3 sm:flex-row"
          >
            <div className="flex-1 space-y-2">
              <Label htmlFor="ticket_number">Ticket/reference number</Label>
              <Input
                id="ticket_number"
                value={ticketNumber}
                onChange={(event) => setTicketNumber(event.target.value)}
                placeholder="GRV-20261202-..."
                maxLength={50}
              />
            </div>
            <Button type="submit" className="sm:mt-6" disabled={tracking}>
              {tracking && <Loader2 className="animate-spin" />}
              {tracking ? "Checking..." : "Track"}
            </Button>
          </form>
        </CardContent>
      </Card>

      {error && (
        <Alert variant="destructive">
          <AlertCircle />
          <AlertTitle>Ticket not available</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {result && (
        <Card>
          <CardHeader>
            <CardTitle>{result.ticket_number}</CardTitle>
            <CardDescription>Grievance tracking details</CardDescription>
          </CardHeader>
          <CardContent className="space-y-5">
            <div className="grid gap-4 sm:grid-cols-3">
              <div>
                <p className="text-sm text-muted-foreground">Department</p>
                <p className="font-medium">{result.department}</p>
              </div>
              <div>
                <p className="text-sm text-muted-foreground">Status</p>
                <Badge>{result.status}</Badge>
              </div>
              <div>
                <p className="text-sm text-muted-foreground">Priority</p>
                <p className="font-medium">{result.priority || "Not set"}</p>
              </div>
            </div>
            <div className="grid gap-4 sm:grid-cols-2 text-sm">
              <div>
                <p className="text-muted-foreground">Created</p>
                <p>{new Date(result.created_at).toLocaleString()}</p>
              </div>
              <div>
                <p className="text-muted-foreground">Updated</p>
                <p>{new Date(result.updated_at).toLocaleString()}</p>
              </div>
            </div>
            <div>
              <p className="mb-2 font-medium">Admin responses</p>
              {result.responses.length === 0 ? (
                <p className="text-sm text-muted-foreground">
                  No responses have been added yet.
                </p>
              ) : (
                <div className="space-y-3">
                  {result.responses.map((response, index) => (
                    <div key={`${response.created_at}-${index}`} className="rounded-lg border p-3">
                      <p>{response.message}</p>
                      <p className="mt-2 text-xs text-muted-foreground">
                        {new Date(response.created_at).toLocaleString()}
                      </p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}

export default function TrackPage() {
  return (
    <main className="flex-1 bg-muted/30">
      <div className="mx-auto max-w-3xl px-4 py-10">
        <Suspense fallback={<p>Loading ticket tracker...</p>}>
          <TrackContent />
        </Suspense>
      </div>
    </main>
  );
}
