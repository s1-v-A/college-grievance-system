# Security & Access Control

## Admin

Only authenticated admins can access the admin module.

Admins can:

- View departments
- Create/edit departments
- View, download, and print the global grievance QR code
- View tickets
- Filter/search tickets
- View ticket details
- Set ticket priority
- Change ticket status
- Respond to tickets

## Public Users

Students and teachers:

- Do not need an account
- Can submit grievances
- Cannot access the admin dashboard
- Cannot view other users' tickets

## Ticket Privacy

A ticket should only be accessible through:

1. The authenticated admin dashboard
2. A secure ticket-tracking mechanism for the person who submitted it

A user must not be able to access another person's ticket simply by changing a ticket ID in the URL.

## Department Privacy

Public users can submit tickets to a department.

Public users cannot:

- View a department's existing tickets
- View department administration data
- Access other departments' private information

## Authentication

Admin passwords must never be stored as plain text.

Passwords must be securely hashed.

Authentication/session details will be finalized during backend implementation.

## API Security

The FastAPI backend must:

- Validate all incoming data
- Authenticate protected requests
- Authorize admin actions
- Never trust data supplied by the frontend
- Prevent unauthorized ticket access
- Avoid exposing sensitive information in API responses

## File Uploads

If attachments are supported:

- Validate file type
- Validate file size
- Generate safe file names
- Do not trust the original file name
- Prevent executable files from being uploaded
- Store uploaded files separately from application code

## Logging

Do not log sensitive personal information unnecessarily.

Passwords and authentication secrets must never be logged.

## Anonymous Submission

V1 does not provide fully anonymous submissions.

The system uses a no-login submission process.

Name, email, and phone are optional.