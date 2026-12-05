"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { AlertCircle, Loader2, Search } from "lucide-react";

import {
  getAdminTickets,
  getDepartments,
  type AdminTicket,
  type Department,
} from "@/lib/api";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";

export default function AdminTicketsPage() {
  const [tickets, setTickets] = useState<AdminTicket[]>([]);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [search, setSearch] = useState("");
  const [departmentId, setDepartmentId] = useState("");
  const [status, setStatus] = useState("");
  const [priority, setPriority] = useState("");
  const [submitterType, setSubmitterType] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([getAdminTickets(), getDepartments()])
      .then(([ticketData, departmentData]) => {
        setTickets(ticketData);
        setDepartments(departmentData);
      })
      .catch((cause) =>
        setError(cause instanceof Error ? cause.message : "Could not load tickets."),
      )
      .finally(() => setLoading(false));
  }, []);

  async function applyFilters() {
    setLoading(true);
    setError("");
    try {
      setTickets(
        await getAdminTickets({
          search: search.trim() || undefined,
          departmentId: departmentId ? Number(departmentId) : undefined,
          status: status || undefined,
          priority: priority || undefined,
          submitterType: submitterType || undefined,
        }),
      );
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not filter tickets.");
    } finally {
      setLoading(false);
    }
  }

  function clearFilters() {
    setSearch("");
    setDepartmentId("");
    setStatus("");
    setPriority("");
    setSubmitterType("");
    setLoading(true);
    getAdminTickets()
      .then(setTickets)
      .catch((cause) =>
        setError(cause instanceof Error ? cause.message : "Could not clear filters."),
      )
      .finally(() => setLoading(false));
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Tickets</h1>
        <p className="text-sm text-muted-foreground">
          Search and review grievance submissions.
        </p>
      </div>

      <div className="grid gap-3 rounded-xl border bg-background p-4 md:grid-cols-6">
        <div className="relative md:col-span-2">
          <Search className="absolute left-3 top-2.5 size-4 text-muted-foreground" />
          <Input
            className="pl-9"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Ticket or name"
          />
        </div>
        <Select value={departmentId} onValueChange={setDepartmentId}>
          <SelectTrigger className="h-9 w-full">
            <SelectValue placeholder="Department" />
          </SelectTrigger>
          <SelectContent>
            {departments.map((department) => (
              <SelectItem key={department.id} value={String(department.id)}>
                {department.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
        <Select value={status} onValueChange={setStatus}>
          <SelectTrigger className="h-9 w-full"><SelectValue placeholder="Status" /></SelectTrigger>
          <SelectContent>
            {["Submitted", "Under Review", "Responded", "Resolved", "Closed"].map((item) => (
              <SelectItem key={item} value={item}>{item}</SelectItem>
            ))}
          </SelectContent>
        </Select>
        <Select value={priority} onValueChange={setPriority}>
          <SelectTrigger className="h-9 w-full"><SelectValue placeholder="Priority" /></SelectTrigger>
          <SelectContent>
            {["Low", "Medium", "High", "Urgent"].map((item) => (
              <SelectItem key={item} value={item}>{item}</SelectItem>
            ))}
          </SelectContent>
        </Select>
        <Select value={submitterType} onValueChange={setSubmitterType}>
          <SelectTrigger className="h-9 w-full"><SelectValue placeholder="Submitter" /></SelectTrigger>
          <SelectContent>
            <SelectItem value="Student">Student</SelectItem>
            <SelectItem value="Teacher">Teacher</SelectItem>
          </SelectContent>
        </Select>
        <div className="flex gap-2 md:col-span-6">
          <button
            type="button"
            onClick={() => void applyFilters()}
            className="rounded-lg bg-primary px-3 py-2 text-sm text-primary-foreground"
          >
            Apply filters
          </button>
          <button
            type="button"
            onClick={clearFilters}
            className="rounded-lg border px-3 py-2 text-sm"
          >
            Clear
          </button>
        </div>
      </div>

      {error && (
        <Alert variant="destructive">
          <AlertCircle />
          <AlertTitle>Tickets unavailable</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}
      {loading ? (
        <div className="flex items-center gap-2 text-muted-foreground">
          <Loader2 className="animate-spin" />
          Loading tickets...
        </div>
      ) : tickets.length === 0 ? (
        <div className="rounded-xl border bg-background p-10 text-center text-muted-foreground">
          No tickets match the selected filters.
        </div>
      ) : (
        <div className="rounded-xl border bg-background">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Ticket</TableHead>
                <TableHead>Department</TableHead>
                <TableHead>Submitter</TableHead>
                <TableHead>Category</TableHead>
                <TableHead>Priority</TableHead>
                <TableHead>Status</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {tickets.map((ticket) => (
                <TableRow key={ticket.id}>
                  <TableCell>
                    <Link
                      href={`/admin/tickets/${ticket.id}`}
                      className="font-medium text-primary hover:underline"
                    >
                      {ticket.ticket_number}
                    </Link>
                  </TableCell>
                  <TableCell>{ticket.department_name}</TableCell>
                  <TableCell>{ticket.submitter_name || "Not provided"}</TableCell>
                  <TableCell className="max-w-72 truncate">{ticket.category}</TableCell>
                  <TableCell>{ticket.priority || "Not set"}</TableCell>
                  <TableCell><Badge>{ticket.status}</Badge></TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      )}
    </div>
  );
}
