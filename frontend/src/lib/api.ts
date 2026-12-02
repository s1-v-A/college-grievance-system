export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://localhost:8000";

export type PublicDepartment = {
  id: number;
  name: string;
  code: string;
  description: string | null;
  qr_token: string;
};

export type SubmissionResponse = {
  id: number;
  ticket_number: string;
  department_id: number;
  submitter_type: "Student" | "Teacher";
  status: string;
  created_at: string;
};

export type TrackingResponse = {
  ticket_number: string;
  department: string;
  status: string;
  priority: string | null;
  subject: string;
  created_at: string;
  updated_at: string;
  responses: Array<{ message: string; created_at: string }>;
};

async function readError(response: Response) {
  let detail = "The request could not be completed.";
  try {
    const body = await response.json();
    if (typeof body.detail === "string") {
      detail = body.detail;
    } else if (Array.isArray(body.detail)) {
      detail = body.detail
        .map((item: { msg?: string }) => item.msg)
        .filter(Boolean)
        .join(". ");
    }
  } catch {
    // Keep the default error message.
  }
  return detail;
}

export async function getPublicDepartments(): Promise<PublicDepartment[]> {
  const response = await fetch(`${API_BASE_URL}/public/departments`, {
    cache: "no-store",
  });
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

export async function getPublicDepartment(
  qrToken: string,
): Promise<PublicDepartment> {
  const response = await fetch(
    `${API_BASE_URL}/public/departments/${encodeURIComponent(qrToken)}`,
    { cache: "no-store" },
  );
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

export async function submitGrievance(
  departmentToken: string,
  payload: FormData,
): Promise<SubmissionResponse> {
  const response = await fetch(
    `${API_BASE_URL}/grievance/${encodeURIComponent(departmentToken)}/submit`,
    { method: "POST", body: payload },
  );
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

export async function trackTicket(
  ticketNumber: string,
): Promise<TrackingResponse> {
  const response = await fetch(`${API_BASE_URL}/public/tickets/track`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ ticket_number: ticketNumber }),
    cache: "no-store",
  });
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}
