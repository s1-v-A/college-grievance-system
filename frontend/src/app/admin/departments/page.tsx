"use client";

import { useEffect, useState } from "react";
import { AlertCircle, Loader2, Plus } from "lucide-react";
import { QRCodeSVG } from "qrcode.react";

import {
  createDepartment,
  getDepartments,
  updateDepartment,
  type Department,
} from "@/lib/api";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";

export default function AdminDepartmentsPage() {
  const [departments, setDepartments] = useState<Department[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [editing, setEditing] = useState<Department | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [copiedUrl, setCopiedUrl] = useState("");

  function loadDepartments() {
    setLoading(true);
    getDepartments()
      .then(setDepartments)
      .catch((cause) =>
        setError(cause instanceof Error ? cause.message : "Could not load departments."),
      )
      .finally(() => setLoading(false));
  }

  useEffect(() => {
    getDepartments()
      .then(setDepartments)
      .catch((cause) =>
        setError(cause instanceof Error ? cause.message : "Could not load departments."),
      )
      .finally(() => setLoading(false));
  }, []);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    const form = new FormData(event.currentTarget);
    const name = String(form.get("name") || "").trim();
    const code = String(form.get("code") || "").trim().toUpperCase();
    const description = String(form.get("description") || "").trim();
    if (name.length < 2 || code.length < 2) {
      setError("Name and code must contain at least 2 characters.");
      return;
    }
    setSaving(true);
    try {
      if (editing) {
        await updateDepartment(editing.id, {
          name,
          code,
          description: description || null,
        });
      } else {
        await createDepartment({
          name,
          code,
          description: description || null,
        });
      }
      setShowForm(false);
      setEditing(null);
      loadDepartments();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not save department.");
    } finally {
      setSaving(false);
    }
  }

  function openCreate() {
    setEditing(null);
    setShowForm(true);
    setError("");
  }

  function openEdit(department: Department) {
    setEditing(department);
    setShowForm(true);
    setError("");
  }

  function grievanceUrl(department: Department) {
    if (typeof window === "undefined") return department.grievance_url;
    return `${window.location.origin}/grievance/${department.qr_token}`;
  }

  async function copyUrl(url: string) {
    await navigator.clipboard.writeText(url);
    setCopiedUrl(url);
    window.setTimeout(() => setCopiedUrl(""), 2000);
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Departments</h1>
          <p className="text-sm text-muted-foreground">
            Manage department grievance links and QR codes.
          </p>
        </div>
        <Button onClick={openCreate}>
          <Plus />
          Create department
        </Button>
      </div>

      {error && (
        <Alert variant="destructive">
          <AlertCircle />
          <AlertTitle>Department action failed</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {showForm && (
        <Card>
          <CardHeader>
            <CardTitle>{editing ? "Edit department" : "Create department"}</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="grid gap-4 md:grid-cols-2">
              <div className="space-y-2">
                <Label htmlFor="name">Department name</Label>
                <Input
                  id="name"
                  name="name"
                  defaultValue={editing?.name || ""}
                  required
                  minLength={2}
                  maxLength={255}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="code">Department code</Label>
                <Input
                  id="code"
                  name="code"
                  defaultValue={editing?.code || ""}
                  required
                  minLength={2}
                  maxLength={50}
                  pattern="[A-Za-z0-9_-]+"
                />
              </div>
              <div className="space-y-2 md:col-span-2">
                <Label htmlFor="description">Description</Label>
                <Textarea
                  id="description"
                  name="description"
                  defaultValue={editing?.description || ""}
                  maxLength={2000}
                  rows={3}
                />
              </div>
              <div className="flex gap-2 md:col-span-2">
                <Button type="submit" disabled={saving}>
                  {saving && <Loader2 className="animate-spin" />}
                  {editing ? "Save changes" : "Create department"}
                </Button>
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => {
                    setShowForm(false);
                    setEditing(null);
                  }}
                >
                  Cancel
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      {loading ? (
        <div className="flex items-center gap-2 text-muted-foreground">
          <Loader2 className="animate-spin" />
          Loading departments...
        </div>
      ) : departments.length === 0 ? (
        <div className="rounded-xl border bg-background p-10 text-center text-muted-foreground">
          No departments have been created.
        </div>
      ) : (
        <div className="grid gap-4 lg:grid-cols-2">
          {departments.map((department) => {
            const url = grievanceUrl(department);
            return (
              <Card key={department.id}>
                <CardHeader className="flex-row items-start justify-between">
                  <div>
                    <CardTitle>{department.name}</CardTitle>
                    <Badge className="mt-2">{department.code}</Badge>
                  </div>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => openEdit(department)}
                  >
                    Edit
                  </Button>
                </CardHeader>
                <CardContent className="space-y-4">
                  {department.description && (
                    <p className="text-sm text-muted-foreground">
                      {department.description}
                    </p>
                  )}
                  <div className="flex flex-col items-center gap-3 rounded-lg border p-4 sm:flex-row">
                    <QRCodeSVG value={url} size={144} level="M" />
                    <div className="min-w-0 flex-1">
                      <p className="text-sm text-muted-foreground">Grievance URL</p>
                      <p className="mt-1 break-all text-sm font-medium">{url}</p>
                      <Button
                        type="button"
                        variant="outline"
                        size="sm"
                        className="mt-3"
                        onClick={() => void copyUrl(url)}
                      >
                        {copiedUrl === url ? "Copied" : "Copy URL"}
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
}
