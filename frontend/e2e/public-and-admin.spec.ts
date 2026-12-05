import { expect, test } from "@playwright/test";

const API = "http://127.0.0.1:8000";
const initialDepartment = {
  id: 1,
  name: "Student Services",
  code: "STUDENT",
  description: "Student support",
  created_at: "2026-12-02T12:00:00Z",
  updated_at: "2026-12-02T12:00:00Z",
};
let department: {
  id: number;
  name: string;
  code: string;
  description: string | null;
  created_at: string;
  updated_at: string;
} = { ...initialDepartment };

const ticket = {
  id: 1,
  ticket_number: "GRV-20261202-1234567890ABCDEF",
  department_id: 1,
  department_name: "Student Services",
  submitter_type: "Student",
  submitter_name: null,
  submitter_email: "alex@example.com",
  submitter_phone: "+1 555 123 4567",
  category: "Student Support",
  description: "The hostel room has a maintenance issue.",
  priority: "Medium",
  status: "Submitted",
  created_at: "2026-12-02T12:00:00Z",
  updated_at: "2026-12-02T12:00:00Z",
  responses: [] as Array<{
    id: number;
    admin_id: number;
    message: string;
    created_at: string;
  }>,
  attachment_original_name: "evidence.pdf",
  attachment_content_type: "application/pdf",
  attachment_size: 18,
};

async function mockPublicApi(page: import("@playwright/test").Page) {
  department = { ...initialDepartment };
  await page.route(`${API}/public/departments`, (route) =>
    route.fulfill({ json: [department] }),
  );
  await page.route(`${API}/public/departments/grievance-url`, (route) =>
    route.fulfill({ json: { url: "http://localhost:3000/grievance" } }),
  );
  await page.route(`${API}/grievance`, (route) =>
    route.fulfill({
      status: 201,
      json: {
        id: 1,
        ticket_number: ticket.ticket_number,
        department_id: 1,
        submitter_type: "Student",
        status: "Submitted",
        created_at: ticket.created_at,
      },
    }),
  );
  await page.route(`${API}/public/tickets/track`, (route) =>
    route.fulfill({
      json: {
        ticket_number: ticket.ticket_number,
        department: "Student Services",
        status: "Responded",
        priority: "High",
        created_at: ticket.created_at,
        updated_at: ticket.updated_at,
        responses: [
          {
            message: "Maintenance team assigned.",
            created_at: "2026-12-02T13:00:00Z",
          },
        ],
      },
    }),
  );
}

async function mockAdminApi(page: import("@playwright/test").Page) {
  department = { ...initialDepartment };
  await page.route(`${API}/auth/login`, (route) =>
    route.fulfill({ json: { access_token: "test-admin-token", token_type: "bearer" } }),
  );
  await page.route(`${API}/auth/me`, (route) =>
    route.fulfill({
      json: { id: 1, name: "Admin User", email: "admin@example.com" },
    }),
  );
  await page.route(`${API}/admin/departments`, (route) => {
    if (route.request().method() === "GET") {
      return route.fulfill({ json: [department] });
    }
    const payload = route.request().postDataJSON() as {
      name: string;
      code: string;
      description?: string | null;
    };
    department = {
      ...department,
      id: 2,
      name: payload.name,
      code: payload.code,
      description: payload.description || null,
    };
    return route.fulfill({ status: 201, json: department });
  });
  await page.route(`${API}/admin/departments/**`, (route) => {
    if (route.request().method() === "PATCH") {
      department = { ...department, name: "Student Experience" };
      return route.fulfill({ json: department });
    }
    return route.fulfill({ json: department });
  });
  await page.route(`${API}/admin/tickets`, (route) =>
    route.fulfill({ json: [ticket] }),
  );
  await page.route(`${API}/admin/tickets/1/attachment`, (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/pdf",
      headers: { "content-disposition": 'attachment; filename="evidence.pdf"' },
      body: "%PDF-1.4-test",
    }),
  );
  await page.route(`${API}/admin/tickets/**`, (route) => {
    const method = route.request().method();
    if (route.request().url().endsWith("/attachment")) {
      return route.fulfill({
        status: 200,
        contentType: "application/pdf",
        headers: { "content-disposition": 'attachment; filename="evidence.pdf"' },
        body: "%PDF-1.4-test",
      });
    }
    if (method === "GET") return route.fulfill({ json: ticket });
    return route.fulfill({ json: { ...ticket } });
  });
  await page.route(`${API}/admin/tickets/1/responses`, (route) =>
    (ticket.responses.push({
      id: 1,
      admin_id: 1,
      message: "Maintenance team assigned.",
      created_at: "2026-12-02T13:00:00Z",
    }),
    route.fulfill({
      status: 201,
      json: ticket.responses[0],
    })),
  );
}

test("unknown pages show 404 navigation", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/does-not-exist");
  await expect(page.getByText("Page not found")).toBeVisible();
  await expect(page.getByRole("link", { name: "Go home" })).toBeVisible();
  await expect(
    page.getByRole("main").getByRole("link", { name: "Track ticket" }),
  ).toBeVisible();
});

test("public grievance submission", async ({ page }) => {
  await mockPublicApi(page);
  await page.goto("/grievance");
  await page.getByLabel("Department *").click();
  await page.getByRole("option", { name: "Student Services" }).click();
  await page.getByLabel("Name (optional)").fill("Alex Student");
  await page.getByLabel("Email").fill("alex@example.com");
  await page.getByLabel("Category *").click();
  await page.getByRole("option", { name: "Student Support" }).click();
  await page.getByLabel("Description *").fill("The hostel room has a maintenance issue.");
  await page.getByRole("button", { name: "Submit grievance" }).click();
  await expect(page).toHaveURL(/grievance\/success/);
  await expect(page.getByText(ticket.ticket_number)).toBeVisible();
});

test("global grievance QR opens a form with free department selection", async ({ page }) => {
  await mockPublicApi(page);
  await mockAdminApi(page);
  await page.addInitScript(() =>
    window.localStorage.setItem("college_grievance_admin_token", "test-admin-token"),
  );
  await page.goto("/admin/grievance-qr");
  await expect(
    page.getByRole("img", { name: "Global college grievance form QR code" }),
  ).toBeVisible();
  await expect(page.getByRole("link", { name: "http://localhost:3000/grievance" })).toHaveAttribute(
    "href",
    "http://localhost:3000/grievance",
  );
  const downloadPromise = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download QR" }).click();
  expect((await downloadPromise).suggestedFilename()).toBe("college-grievance-qr.svg");
  await page.evaluate(() => {
    window.print = () => {
      document.documentElement.dataset.printRequested = "true";
    };
  });
  await page.getByRole("button", { name: "Print QR" }).click();
  await expect(page.locator("html")).toHaveAttribute("data-print-requested", "true");
  await page.goto("/grievance");
  await page.getByLabel("Department *").click();
  await page.getByRole("option", { name: "Student Services" }).click();
  await page.getByLabel("Category *").click();
  await page.getByRole("option", { name: "Facilities" }).click();
  await page.getByLabel("Description *").fill("The library air conditioner is not working.");
  await page.getByRole("button", { name: "Submit grievance" }).click();
  await expect(page).toHaveURL(/grievance\/success/);
});

test("public ticket tracking", async ({ page }) => {
  await mockPublicApi(page);
  await page.goto("/track");
  await page.getByLabel("Ticket/reference number").fill(ticket.ticket_number);
  await page.getByRole("button", { name: "Track" }).click();
  await expect(page.getByText("Maintenance team assigned.")).toBeVisible();
  await expect(page.getByText("Responded")).toBeVisible();
});

test("admin login and dashboard protection", async ({ page }) => {
  await mockAdminApi(page);
  await page.goto("/admin");
  await expect(page).toHaveURL(/admin\/login/);
  await page.getByLabel("Email").fill("admin@example.com");
  await page.getByLabel("Password").fill("correct-password");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL(/\/admin$/);
  await expect(page.getByText("Admin User")).toBeVisible();
});

test("admin ticket filtering and detail viewing", async ({ page }) => {
  await mockAdminApi(page);
  await page.addInitScript(() =>
    window.localStorage.setItem("college_grievance_admin_token", "test-admin-token"),
  );
  await page.goto("/admin/tickets");
  await expect(page.getByText(ticket.ticket_number)).toBeVisible();
  await page.getByPlaceholder("Ticket or name").fill("GRV-");
  await page.getByRole("button", { name: "Apply filters" }).click();
  await expect(page.getByText("Not provided")).toBeVisible();
  await page.getByRole("link", { name: ticket.ticket_number }).click();
  await expect(page).toHaveURL(/\/admin\/tickets\/1$/);
  await expect(page.getByText("The hostel room has a maintenance issue.")).toBeVisible();
  await expect(page.getByText("Not provided")).toBeVisible();
});

test("admin status, priority, and response updates", async ({ page }) => {
  await mockAdminApi(page);
  await page.addInitScript(() =>
    window.localStorage.setItem("college_grievance_admin_token", "test-admin-token"),
  );
  await page.goto("/admin/tickets/1");
  await page.getByLabel("Priority").click();
  await page.getByRole("option", { name: "High" }).click();
  await page.getByLabel("Status").click();
  await page.getByRole("option", { name: "Under Review" }).click();
  await page.getByLabel("Add response").fill("Maintenance team assigned.");
  await page.getByRole("button", { name: "Add response" }).click();
  await expect(page.getByText("Maintenance team assigned.").last()).toBeVisible();
});

test("department create and edit UI", async ({ page }) => {
  await mockAdminApi(page);
  await page.addInitScript(() =>
    window.localStorage.setItem("college_grievance_admin_token", "test-admin-token"),
  );
  await page.goto("/admin/departments");
  await page.getByRole("button", { name: "Create department" }).first().click();
  await page.getByLabel("Department name").fill("Examinations");
  await page.getByLabel("Department code").fill("EXAM");
  await page.locator("form").getByRole("button", { name: "Create department" }).click();
  await expect(page.getByText("Examinations", { exact: true }).first()).toBeVisible();
  await page.getByRole("button", { name: "Edit" }).click();
  await page.getByLabel("Department name").fill("Student Experience");
  await page.getByRole("button", { name: "Save changes" }).click();
  await expect(page.getByText("Student Experience")).toBeVisible();
});

test("attachment upload and authenticated download", async ({ page }) => {
  await mockPublicApi(page);
  await mockAdminApi(page);
  await page.goto("/grievance");
  await page.getByLabel("Department *").click();
  await page.getByRole("option", { name: "Student Services" }).click();
  await page.getByLabel("Name (optional)").fill("Upload Student");
  await page.getByLabel("Category *").click();
  await page.getByRole("option", { name: "Student Support" }).click();
  await page.getByLabel("Description *").fill("This grievance contains an uploaded PDF.");
  await page.getByLabel("Attachment").setInputFiles({
    name: "evidence.pdf",
    mimeType: "application/pdf",
    buffer: Buffer.from("%PDF-1.4-test"),
  });
  await page.getByRole("button", { name: "Submit grievance" }).click();
  await expect(page).toHaveURL(/grievance\/success/);

  await page.addInitScript(() =>
    window.localStorage.setItem("college_grievance_admin_token", "test-admin-token"),
  );
  await page.goto("/admin/tickets/1");
  const downloadPromise = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download" }).click();
  const download = await downloadPromise;
  expect(download.suggestedFilename()).toBe("evidence.pdf");
});
