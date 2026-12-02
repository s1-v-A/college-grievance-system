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

export type AdminProfile = {
  id: number;
  name: string;
  email: string;
};

export type Department = {
  id: number;
  name: string;
  code: string;
  description: string | null;
  qr_token: string;
  grievance_url: string;
  created_at: string;
  updated_at: string;
};

export type AdminTicket = {
  id: number;
  ticket_number: string;
  department_id: number;
  department_name: string;
  submitter_type: string;
  submitter_name: string;
  category: string;
  subject: string;
  priority: string | null;
  status: string;
  created_at: string;
  updated_at: string;
};

export type AdminTicketDetail = AdminTicket & {
  submitter_email: string | null;
  submitter_phone: string | null;
  description: string;
  responses: Array<{
    id: number;
    admin_id: number;
    message: string;
    created_at: string;
  }>;
  attachment_original_name: string | null;
  attachment_content_type: string | null;
  attachment_size: number | null;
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

export const ADMIN_TOKEN_KEY = "college_grievance_admin_token";

export function getAdminToken() {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(ADMIN_TOKEN_KEY);
}

export function setAdminToken(token: string) {
  window.localStorage.setItem(ADMIN_TOKEN_KEY, token);
}

export function clearAdminToken() {
  window.localStorage.removeItem(ADMIN_TOKEN_KEY);
}

async function adminRequest(
  path: string,
  init: RequestInit = {},
): Promise<Response> {
  const token = getAdminToken();
  const headers = new Headers(init.headers);
  if (token) headers.set("Authorization", `Bearer ${token}`);
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers,
    cache: "no-store",
  });
  if (response.status === 401) clearAdminToken();
  return response;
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

export async function adminLogin(
  email: string,
  password: string,
): Promise<{ access_token: string }> {
  const response = await fetch(`${API_BASE_URL}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

export async function getAdminProfile(): Promise<AdminProfile> {
  const response = await adminRequest("/auth/me");
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

export async function getAdminTickets(params: {
  search?: string;
  departmentId?: number;
  status?: string;
  priority?: string;
  submitterType?: string;
} = {}): Promise<AdminTicket[]> {
  const query = new URLSearchParams();
  if (params.search) query.set("search", params.search);
  if (params.departmentId) query.set("department_id", String(params.departmentId));
  if (params.status) query.set("status", params.status);
  if (params.priority) query.set("priority", params.priority);
  if (params.submitterType) query.set("submitter_type", params.submitterType);
  const suffix = query.toString() ? `?${query}` : "";
  const response = await adminRequest(`/admin/tickets${suffix}`);
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

export async function getAdminTicket(id: number): Promise<AdminTicketDetail> {
  const response = await adminRequest(`/admin/tickets/${id}`);
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

export async function updateTicketPriority(
  id: number,
  priority: string,
): Promise<AdminTicketDetail> {
  const response = await adminRequest(`/admin/tickets/${id}/priority`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ priority }),
  });
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

export async function updateTicketStatus(
  id: number,
  status: string,
): Promise<AdminTicketDetail> {
  const response = await adminRequest(`/admin/tickets/${id}/status`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status }),
  });
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

export async function addTicketResponse(
  id: number,
  message: string,
) {
  const response = await adminRequest(`/admin/tickets/${id}/responses`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message }),
  });
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

export async function downloadTicketAttachment(
  id: number,
  fallbackFilename = "attachment",
) {
  const response = await adminRequest(`/admin/tickets/${id}/attachment`);
  if (!response.ok) throw new Error(await readError(response));
  const blob = await response.blob();
  const disposition = response.headers.get("content-disposition") || "";
  const match = disposition.match(/filename="?([^";]+)"?/);
  return { blob, filename: match?.[1] || fallbackFilename };
}

export async function getDepartments(): Promise<Department[]> {
  const response = await adminRequest("/admin/departments");
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

export async function createDepartment(payload: {
  name: string;
  code: string;
  description?: string | null;
}): Promise<Department> {
  const response = await adminRequest("/admin/departments", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

export async function updateDepartment(
  id: number,
  payload: { name?: string; code?: string; description?: string | null },
): Promise<Department> {
  const response = await adminRequest(`/admin/departments/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}
