# System Architecture

## Overview

The application consists of three main parts:

1. Next.js frontend
2. FastAPI backend
3. PostgreSQL database

The frontend communicates with the backend through REST APIs.

## High-Level Architecture

Browser
   |
   | HTTP/HTTPS
   ↓
Next.js Frontend
   |
   | REST API
   ↓
FastAPI Backend
   |
   | SQLAlchemy
   ↓
PostgreSQL Database


## Main Modules

### Public Grievance Module

Used by students and teachers.

Grievances do not support file attachments in V1.

Flow:

QR Code / Website
        ↓
Next.js Grievance Form
        ↓
FastAPI API
        ↓
PostgreSQL
        ↓
Ticket Created


### Admin Module

Used by the college administrator.

Flow:

Admin
  ↓
Next.js Admin Dashboard
  ↓
FastAPI API
  ↓
PostgreSQL
  ↓
Tickets / Departments / Responses


## Global Grievance QR Flow

The global grievance URL is `/grievance`, based on `PUBLIC_BASE_URL`.

Example:

/grievance

The single reusable QR code points to this URL.

When the QR code is scanned:
1. User opens the normal grievance form.
2. User selects a department from the current public department list.
3. User fills the grievance details.
4. Frontend submits the department ID and form data to FastAPI.
5. FastAPI validates the department and stores the ticket.
6. System generates a ticket ID.


## Admin Ticket Flow

1. Admin logs in.
2. Admin opens the ticket dashboard.
3. Backend verifies admin authentication.
4. Tickets are retrieved from PostgreSQL.
5. Admin opens a ticket.
6. Admin reviews the grievance.
7. Admin can set priority/status.
8. Admin can submit a response.
9. Response is stored with the ticket.


## Authentication

Only administrators require authentication in V1.

Students and teachers do not need accounts to submit grievances.

Authentication uses bcrypt password hashes and JWT bearer tokens.
Protected admin routes use the `get_current_admin` FastAPI dependency.


## Backend Responsibilities

FastAPI will handle:

- Authentication
- Department management
- Ticket creation
- Ticket retrieval
- Ticket updates
- Ticket status management
- Admin responses
- Validation
- Authorization


## Frontend Responsibilities

Next.js will handle:

- Public grievance forms
- Global grievance QR display and download
- Admin dashboard
- Ticket views
- Department management UI
- Forms and validation feedback
- Loading/error states


## Database Responsibilities

PostgreSQL will store:

- Admin information
- Departments
- Tickets
- Responses
- Ticket status/history
- Other required application data


## Important Rule

The frontend must not directly access PostgreSQL.

All database operations must go through the FastAPI backend.