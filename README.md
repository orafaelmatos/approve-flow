# ProcureFlow

ProcureFlow is a full stack corporate approval portal for purchase requisitions and purchase orders. It simulates a real enterprise workflow where PR/PO records are created manually or imported from SAP, routed through configurable approvals, audited end-to-end, and synchronized through integration adapters.

## Business problem

Procurement approvals often live across email, spreadsheets, ERP screens, and undocumented manual steps. ProcureFlow demonstrates a cleaner model:

- create or import PR/PO requests
- enforce approval rules by amount and priority
- approve or reject with comments
- track audit history and integration events
- monitor operational metrics in real time
- stay ready for Azure and Microsoft identity integration

## Stack

### Frontend

- Next.js
- React
- TypeScript
- Tailwind CSS
- shadcn-inspired UI structure
- TanStack Query
- React Hook Form
- Zod
- Recharts

### Backend

- Python 3.12
- FastAPI
- SQLAlchemy async
- Pydantic
- Alembic
- PostgreSQL locally
- SQL Server-ready modeling notes

### Platform and infra

- Docker
- Docker Compose
- GitHub Actions
- Server-Sent Events
- structured JSON logs
- health/readiness endpoints
- in-memory metrics and tracing IDs
- Azure adapters and mocks

## Architecture

- Frontend: [docs/architecture.md](/Users/matos/Documents/projects/procure-flow/docs/architecture.md:1)
- Database notes: [docs/database-notes.md](/Users/matos/Documents/projects/procure-flow/docs/database-notes.md:1)

## Project structure

```text
procureflow/
├── apps/
│   ├── api/
│   └── web/
├── packages/
│   └── shared/
├── docs/
├── infra/
└── .github/
```

## Demo credentials

```text
admin@procureflow.local
Demo123!
```

Seed data includes:

- 1 admin
- 2 approvers
- 1 finance user
- 3 requesters
- 15 purchase requests
- pending, completed, rejected, cancelled, draft, and integration-failed scenarios
- 2 failed integration events
- audit and approval history

## Local setup

### Option 1: Docker

```bash
docker compose up --build
```

Endpoints:

- Frontend: `http://localhost:3000`
- API docs: `http://localhost:8000/docs`
- API health: `http://localhost:8000/api/health`

### Option 2: Run services manually

Backend:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r apps/api/requirements.txt
cd apps/api
uvicorn app.main:app --reload
```

Frontend:

```bash
npm install
npm --workspace @procureflow/web run dev
```

## Authentication

The default local provider uses JWT access and refresh tokens. The backend is also structured with an Entra-compatible auth abstraction so OIDC/OAuth integration can be added without redesigning route-level authorization.

Implemented security controls:

- JWT access + refresh tokens
- RBAC by profile
- route protection on frontend and backend
- request validation with Pydantic and Zod
- rate limiting
- centralized error handling
- CORS
- token-safe logging

## Core flows

### Purchase requests

- `GET /api/purchase-requests`
- `POST /api/purchase-requests`
- `GET /api/purchase-requests/{id}`
- `PATCH /api/purchase-requests/{id}`
- `DELETE /api/purchase-requests/{id}`
- `POST /api/purchase-requests/{id}/submit`
- `POST /api/purchase-requests/{id}/cancel`
- `POST /api/purchase-requests/{id}/approve`
- `POST /api/purchase-requests/{id}/reject`

### Approval queue

- `GET /api/approvals/pending`
- `GET /api/approvals/history`
- `POST /api/approvals/{id}/approve`
- `POST /api/approvals/{id}/reject`

### SAP integration

- `POST /api/integrations/sap/import`
- `POST /api/integrations/sap/{id}/retry`
- `GET /api/integrations/sap/status`

### Dashboard

- `GET /api/dashboard/summary`
- `GET /api/dashboard/approval-metrics`
- `GET /api/dashboard/spend-by-department`
- `GET /api/dashboard/recent-activity`

### Admin

- `GET /api/admin/users`
- `POST /api/admin/users`
- `PATCH /api/admin/users/{id}`
- `GET /api/admin/approval-rules`
- `PATCH /api/admin/approval-rules`

## SAP integration

The project ships with:

- `MockSAPConnector` for local demos and seed imports
- `RESTSAPConnector` for future real HTTP integration

Outbound approval confirmations generate integration events and can be retried from the UI when failures occur.

## Messaging

Two message-bus paths are modeled:

- `LocalMessageBus` for local execution
- `AzureServiceBusAdapter` for Azure-ready integration points

Current events drive SSE refresh behavior for:

- new requests
- approval routing
- approvals and rejections
- integration success/failure

## Observability

Implemented:

- JSON logs
- correlation IDs
- basic trace IDs
- response-time metrics
- approval/rejection/error counters
- `/api/metrics`
- `/api/health`
- `/api/readiness`
- Application Insights adapter

## Azure readiness

The codebase is structured for:

- Azure Container Apps
- Azure Service Bus
- Azure Key Vault
- Azure Application Insights
- Microsoft Entra ID

Real credentials are not required for local execution because the repository includes local adapters and mocks.

## SQL Server readiness

The current runtime uses PostgreSQL locally, but the schema choices intentionally avoid some PostgreSQL-only shortcuts. See [docs/database-notes.md](/Users/matos/Documents/projects/procure-flow/docs/database-notes.md:1) for migration cautions, type choices, index notes, and performance guidance.

## Testing

Backend:

- `pytest` test suite for auth, rules, creation, approval, rejection, audit, scope, pagination, and SAP paths

Frontend:

- `Vitest` + React Testing Library coverage for login, request form, filters, table rendering, and approval queue interaction

## CI/CD

GitHub Actions runs:

- backend lint and test checks
- frontend lint, typecheck, test, and build
- Dockerfile and Compose validation

Workflow file:

- [.github/workflows/ci.yml](/Users/matos/Documents/projects/procure-flow/.github/workflows/ci.yml:1)

## Limitations

- refresh-token revocation is not persisted
- metrics are in-memory and not yet exported to Prometheus/OpenTelemetry
- admin configuration UI is intentionally lightweight
- SSE is single-process and best suited to demo scale
- SQL Server runtime is prepared conceptually but not shipped as a parallel local service

## Next steps

- replace local auth with real Entra OIDC
- move outbound SAP sync to background workers
- persist richer notifications and attachments
- add contract tests for adapters
- add tenant-aware data partitioning
- add OpenTelemetry export and distributed tracing

