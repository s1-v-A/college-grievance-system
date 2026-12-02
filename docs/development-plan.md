# Development Plan

## Phase 1 — Project Setup
- Create frontend and backend projects
- Configure Git
- Configure environment variables
- Connect FastAPI to PostgreSQL
- Create basic project structure

## Phase 2 — Database
- Create database models
- Configure SQLAlchemy
- Create database migrations
- Create initial admin account

## Phase 3 — Backend Authentication
- Implement admin login
- Implement secure authentication
- Protect admin API endpoints
- Test authentication and authorization

## Phase 4 — Department Management
- Create department API
- List departments
- Generate unique QR token
- Generate department grievance URL
- Admin department management

## Phase 5 — Public Grievance
- Build grievance form
- Department selection
- QR-based department identification
- Form validation
- Ticket creation API
- Submission confirmation

## Phase 6 — Ticket Management
- Admin ticket listing
- Search and filtering
- Ticket details
- Priority management
- Status management
- Admin responses

## Phase 7 — Ticket Tracking
- Public ticket tracking
- Secure ticket access
- Display permitted status and responses

## Phase 8 — File Uploads
- Implement attachment upload
- Validate file type and size
- Secure file storage
- Allow admin to access attachments

## Phase 9 — Testing
- Backend unit tests
- API tests
- Authentication tests
- Public grievance flow tests
- Admin workflow tests
- End-to-end tests with Playwright

## Phase 10 — Security Review
- Input validation
- Authorization checks
- File upload security
- Authentication security
- Ticket access security
- Sensitive data and logging review

## Phase 11 — UI Polish
- Responsive design
- Loading states
- Error handling
- Empty states
- Form feedback
- Accessibility improvements

## Phase 12 — Deployment
- Production environment configuration
- Database deployment
- Backend deployment
- Frontend deployment
- Final testing

## Implemented V1 status

Phases 1 through 10 and the public/admin frontend implementations are present.
Final polish covers production documentation, responsive behavior, navigation,
404 handling, and end-to-end verification.