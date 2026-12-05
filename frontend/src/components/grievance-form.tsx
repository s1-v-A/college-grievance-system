"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AlertCircle, Loader2 } from "lucide-react";

import {
  getPublicDepartments,
  submitGrievance,
  type PublicDepartment,
} from "@/lib/api";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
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
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";

export function GrievanceForm() {
  const router = useRouter();
  const [departments, setDepartments] = useState<PublicDepartment[]>([]);
  const [departmentId, setDepartmentId] = useState("");
  const [loadingDepartments, setLoadingDepartments] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [submitterType, setSubmitterType] = useState("Student");
  const [category, setCategory] = useState("");

  useEffect(() => {
    getPublicDepartments()
      .then(setDepartments)
      .catch((cause) =>
        setError(cause instanceof Error ? cause.message : "Could not load departments."),
      )
      .finally(() => setLoadingDepartments(false));
  }, []);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    if (!departmentId) {
      setError("Please select a department.");
      return;
    }
    if (!category) {
      setError("Please select a category.");
      return;
    }

    const form = new FormData(event.currentTarget);
    form.set("department_id", departmentId);
    form.set("submitter_type", submitterType);
    form.set("category", category);

    const attachment = form.get("attachment");
    if (attachment instanceof File && attachment.size > 0) {
      const allowedTypes = ["application/pdf", "image/png", "image/jpeg"];
      if (!allowedTypes.includes(attachment.type)) {
        setError("Only PDF, PNG, and JPEG attachments are allowed.");
        return;
      }
      if (attachment.size > 5 * 1024 * 1024) {
        setError("The attachment must be 5 MB or smaller.");
        return;
      }
    } else {
      form.delete("attachment");
    }

    setSubmitting(true);
    try {
      const result = await submitGrievance(form);
      const departmentName =
        departments.find((department) => department.id === Number(departmentId))?.name ||
        "Department";
      router.push(
        `/grievance/success?ticket=${encodeURIComponent(result.ticket_number)}&department=${encodeURIComponent(departmentName)}`,
      );
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Submission failed.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Submit a grievance</CardTitle>
        <CardDescription>
          Provide the details below. Fields marked required must be completed.
        </CardDescription>
      </CardHeader>
      <CardContent>
        {error && (
          <Alert variant="destructive" className="mb-6">
            <AlertCircle />
            <AlertTitle>Unable to submit</AlertTitle>
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}
        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="space-y-2">
            <Label htmlFor="department">Department *</Label>
            <Select
              value={departmentId}
              onValueChange={setDepartmentId}
              disabled={loadingDepartments || departments.length === 0}
            >
              <SelectTrigger id="department" className="h-10 w-full">
                <SelectValue
                  placeholder={loadingDepartments ? "Loading departments..." : "Choose a department"}
                />
              </SelectTrigger>
              <SelectContent>
                {departments.map((department) => (
                  <SelectItem key={department.id} value={String(department.id)}>
                    {department.name}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            {!loadingDepartments && departments.length === 0 && (
              <p className="text-sm text-muted-foreground">
                No departments are currently available. Please try again later.
              </p>
            )}
          </div>

          <div className="grid gap-6 md:grid-cols-2">
            <div className="space-y-2">
              <Label htmlFor="submitter_type">Submitter type *</Label>
              <Select value={submitterType} onValueChange={setSubmitterType}>
                <SelectTrigger id="submitter_type" className="h-10 w-full">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="Student">Student</SelectItem>
                  <SelectItem value="Teacher">Teacher</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="space-y-2">
              <Label htmlFor="submitter_name">Name (optional)</Label>
              <Input
                id="submitter_name"
                name="submitter_name"
                maxLength={255}
              />
            </div>
          </div>

          <div className="grid gap-6 md:grid-cols-2">
            <div className="space-y-2">
              <Label htmlFor="submitter_email">Email</Label>
              <Input
                id="submitter_email"
                name="submitter_email"
                type="email"
                maxLength={255}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="submitter_phone">Phone</Label>
              <Input
                id="submitter_phone"
                name="submitter_phone"
                maxLength={50}
              />
            </div>
          </div>

          <div className="space-y-2">
            <Label htmlFor="category">Category *</Label>
            <Select value={category} onValueChange={setCategory}>
              <SelectTrigger id="category" className="h-10 w-full">
                <SelectValue placeholder="Choose a category" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="Academic">Academic</SelectItem>
                <SelectItem value="Administration">Administration</SelectItem>
                <SelectItem value="Facilities">Facilities</SelectItem>
                <SelectItem value="Student Support">Student Support</SelectItem>
                <SelectItem value="Other">Other</SelectItem>
              </SelectContent>
            </Select>
          </div>

          <div className="space-y-2">
            <Label htmlFor="description">Description *</Label>
            <Textarea
              id="description"
              name="description"
              required
              minLength={10}
              maxLength={10000}
              rows={7}
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="attachment">Attachment</Label>
            <Input
              id="attachment"
              name="attachment"
              type="file"
              accept=".pdf,.png,.jpg,.jpeg,application/pdf,image/png,image/jpeg"
            />
            <p className="text-xs text-muted-foreground">
              PDF, PNG, or JPEG. Maximum 5 MB.
            </p>
          </div>

          <Button type="submit" size="lg" className="w-full" disabled={submitting}>
            {submitting && <Loader2 className="animate-spin" />}
            {submitting ? "Submitting..." : "Submit grievance"}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}
