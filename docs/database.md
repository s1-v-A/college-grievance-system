# Database Design

## Admin

Represents an administrator who manages the system.

Fields:
- id
- name
- email
- password_hash
- created_at
- updated_at


## Department

Represents a college department.

Fields:
- id
- name
- code
- description
- qr_token
- created_at
- updated_at


## Ticket

Represents a grievance submitted by a student or teacher.

Fields:
- id
- ticket_number
- department_id
- submitter_type
- submitter_name
- submitter_email
- submitter_phone
- category
- subject
- description
- priority
- status
- created_at
- updated_at


## Ticket Response

Represents a response written by an admin.

Fields:
- id
- ticket_id
- admin_id
- message
- created_at