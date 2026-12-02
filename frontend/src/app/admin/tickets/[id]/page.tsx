"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { AlertCircle, Download, Loader2 } from "lucide-react";

import {
  addTicketResponse,
  downloadTicketAttachment,
  getAdminTicket,
  updateTicketPriority,
  updateTicketStatus,
  type AdminTicketDetail,
} from "@/lib/api";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";

export default function AdminTicketDetailPage() {
  const params = useParams<{ id: string }>();
  const ticketId = Number(params.id);
  const [ticket, setTicket] = useState<AdminTicketDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => {
    if (!ticketId) return;
    getAdminTicket(ticketId)
      .then(setTicket)
      .catch((cause) =>
        setError(cause instanceof Error ? cause.message : "Could not load ticket."),
      )
      .finally(() => setLoading(false));
  }, [ticketId]);

  async function changePriority(priority: string) {
    setSaving(true);
    setError("");
    try {
      setTicket(await updateTicketPriority(ticketId, priority));
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not update priority.");
    } finally {
      setSaving(false);
    }
  }

  async function changeStatus(status: string) {
    setSaving(true);
    setError("");
    try {
      setTicket(await updateTicketStatus(ticketId, status));
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not update status.");
    } finally {
      setSaving(false);
    }
  }

  async function submitResponse(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (message.trim().length < 2) {
      setError("Response must contain at least 2 characters.");
      return;
    }
    setSaving(true);
    setError("");
    try {
      await addTicketResponse(ticketId, message.trim());
      setMessage("");
      setTicket(await getAdminTicket(ticketId));
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not add response.");
    } finally {
      setSaving(false);
    }
  }

  async function downloadAttachment() {
    setError("");
    if (!ticket) return;
    try {
      const result = await downloadTicketAttachment(
        ticketId,
        ticket.attachment_original_name || "attachment",
      );
      const url = URL.createObjectURL(result.blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = result.filename;
      anchor.click();
      URL.revokeObjectURL(url);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not download attachment.");
    }
  }

  if (loading) {
    return (
      <div className="flex items-center gap-2 text-muted-foreground">
        <Loader2 className="animate-spin" />
        Loading ticket...
      </div>
    );
  }

  if (!ticket) {
    return (
      <Alert variant="destructive">
        <AlertCircle />
        <AlertTitle>Ticket unavailable</AlertTitle>
        <AlertDescription>{error || "Ticket not found."}</AlertDescription>
      </Alert>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold">{ticket.ticket_number}</h1>
          <p className="text-sm text-muted-foreground">
            {ticket.department_name} - {ticket.category}
          </p>
        </div>
        <Badge>{ticket.status}</Badge>
      </div>

      {error && (
        <Alert variant="destructive">
          <AlertCircle />
          <AlertTitle>Update failed</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="space-y-6 lg:col-span-2">
          <Card>
            <CardHeader><CardTitle>Grievance details</CardTitle></CardHeader>
            <CardContent className="space-y-5">
              <div>
                <p className="text-sm text-muted-foreground">Subject</p>
                <p className="font-medium">{ticket.subject}</p>
              </div>
              <div>
                <p className="text-sm text-muted-foreground">Description</p>
                <p className="whitespace-pre-wrap">{ticket.description}</p>
              </div>
              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <p className="text-sm text-muted-foreground">Submitter</p>
                  <p className="font-medium">{ticket.submitter_name}</p>
                  <p className="text-sm">{ticket.submitter_type}</p>
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Contact</p>
                  <p>{ticket.submitter_email || "Not provided"}</p>
                  <p>{ticket.submitter_phone || "Not provided"}</p>
                </div>
              </div>
              {ticket.attachment_original_name && (
                <div className="rounded-lg border p-3">
                  <p className="text-sm text-muted-foreground">Attachment</p>
                  <p className="font-medium">{ticket.attachment_original_name}</p>
                  {ticket.attachment_size && (
                    <p className="text-xs text-muted-foreground">
                      {(ticket.attachment_size / 1024).toFixed(1)} KB
                    </p>
                  )}
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    className="mt-3"
                    onClick={() => void downloadAttachment()}
                  >
                    <Download />
                    Download
                  </Button>
                </div>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader><CardTitle>Response history</CardTitle></CardHeader>
            <CardContent className="space-y-3">
              {ticket.responses.length === 0 ? (
                <p className="text-sm text-muted-foreground">No responses yet.</p>
              ) : (
                ticket.responses.map((response) => (
                  <div key={response.id} className="rounded-lg border p-3">
                    <p className="whitespace-pre-wrap">{response.message}</p>
                    <p className="mt-2 text-xs text-muted-foreground">
                      {new Date(response.created_at).toLocaleString()}
                    </p>
                  </div>
                ))
              )}
              <form onSubmit={submitResponse} className="space-y-3 pt-2">
                <Label htmlFor="response">Add response</Label>
                <Textarea
                  id="response"
                  value={message}
                  onChange={(event) => setMessage(event.target.value)}
                  minLength={2}
                  maxLength={10000}
                  rows={5}
                  placeholder="Write a response to the submitter..."
                />
                <Button type="submit" disabled={saving}>
                  {saving && <Loader2 className="animate-spin" />}
                  Add response
                </Button>
              </form>
            </CardContent>
          </Card>
        </div>

        <div className="space-y-6">
          <Card>
            <CardHeader><CardTitle>Management</CardTitle></CardHeader>
            <CardContent className="space-y-5">
              <div className="space-y-2">
                <Label>Priority</Label>
                <Select
                  value={ticket.priority || ""}
                  onValueChange={(value) => void changePriority(value)}
                  disabled={saving}
                >
                  <SelectTrigger aria-label="Priority" className="h-9 w-full">
                    <SelectValue placeholder="Not set" />
                  </SelectTrigger>
                  <SelectContent>
                    {["Low", "Medium", "High", "Urgent"].map((item) => (
                      <SelectItem key={item} value={item}>{item}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-2">
                <Label>Status</Label>
                <Select
                  value={ticket.status}
                  onValueChange={(value) => void changeStatus(value)}
                  disabled={saving}
                >
                  <SelectTrigger aria-label="Status" className="h-9 w-full">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {["Submitted", "Under Review", "Responded", "Resolved", "Closed"].map((item) => (
                      <SelectItem key={item} value={item}>{item}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="text-sm">
                <p className="text-muted-foreground">Created</p>
                <p>{new Date(ticket.created_at).toLocaleString()}</p>
                <p className="mt-3 text-muted-foreground">Updated</p>
                <p>{new Date(ticket.updated_at).toLocaleString()}</p>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
