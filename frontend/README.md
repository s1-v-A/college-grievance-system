# College Grievance Frontend

Next.js frontend for public grievance submission/tracking and the protected
admin console.

## Development

```bash
npm install
cp .env.example .env.local
npm run dev
```

Set `NEXT_PUBLIC_API_URL` to the FastAPI origin.

## Checks

```bash
npm run lint
npm run build
npx playwright install chromium
npm run test:e2e
```

Playwright expects the frontend on `http://127.0.0.1:3000` and mocks backend
API routes in its critical-flow tests.
