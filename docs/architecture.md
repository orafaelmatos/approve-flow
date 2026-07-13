# ProcureFlow Architecture

## Overview

ProcureFlow is an interview-scoped full stack portal for PR/PO approvals, built as a small monorepo with:

- `apps/api`: FastAPI backend with async SQLAlchemy, JWT auth, approval orchestration, SAP/Azure adapters, and SSE.
- `apps/web`: Next.js frontend with client-side auth, TanStack Query, RHF, Zod, Recharts, and route-protected workflows.
- `packages/shared`: shared TypeScript domain types used across the frontend feature surface.

## Frontend architecture

The frontend uses the Next.js App Router with a protected route group:

- `/login`: local development authentication entry point.
- `/dashboard`: operational summary and metrics.
- `/purchase-requests`: request list, filters, creation, and drill-down.
- `/approvals`: live approval queue with quick actions.
- `/integrations`: SAP event monitoring and retry controls.
- `/admin`: RBAC and rule visibility.

Key frontend decisions:

- TanStack Query handles caching, invalidation, and stale data refresh.
- `useRealtimeBridge` attaches to the SSE stream and invalidates relevant query keys when approval or integration events arrive.
- React Hook Form and Zod manage validation for login and request creation.
- Recharts powers dashboard charts without adding a heavier visualization layer.
- Styling follows a shadcn-inspired component structure in `components/ui`.

Trade-off:

- Client-side auth state is intentionally simple for demo speed. A production system would normally move token handling to secure cookies and server-aware session middleware.

## Backend architecture

The backend is layered to keep business rules out of the route handlers:

- `api/routes`: thin HTTP layer.
- `services`: approval orchestration, auth, dashboard aggregation, admin operations, integrations, and audit creation.
- `models`: SQLAlchemy models with enum-driven status fields and indexed request attributes.
- `schemas`: Pydantic request/response models.
- `integrations`: SAP and Azure adapters, each with local-ready mocks.
- `messaging`: local message bus plus Azure Service Bus-compatible adapter surface.
- `observability`: metrics registry and structured logging helpers.

Core flow:

1. A requester creates or imports a PR/PO.
2. The backend validates the payload and approval rules.
3. The rule service assigns approval levels based on threshold configuration.
4. Approval steps are created with current and future statuses.
5. Approval or rejection actions update the request, create audit entries, and publish realtime events.
6. Final approval triggers the SAP outbound integration service.

## SAP integration

Two connector implementations are defined behind the same interface:

- `MockSAPConnector`: generates realistic imported data and accepts outbound approval results.
- `RESTSAPConnector`: prepared for real HTTP integration when endpoints and credentials become available.

The import flow creates internal requests and submits them into the workflow automatically. Outbound confirmation writes an `IntegrationEvent`, attempts delivery, and then marks the request as `completed` or `integration_failed`.

## Messaging

The message abstraction has two implementations:

- `LocalMessageBus`: default for local development and tests.
- `AzureServiceBusAdapter`: compatible surface for future Service Bus wiring.

Current event topics include:

- `purchase_request.created`
- `approval.requested`
- `purchase_request.approved`
- `purchase_request.rejected`
- `integration.completed`
- `integration.failed`

## Authentication and OAuth strategy

The demo flow uses a local JWT provider so the project works immediately. The auth module is structured to allow a second provider that is compatible with Microsoft Entra ID.

Implemented today:

- local login via email/password
- access + refresh JWT tokens
- RBAC enforcement in API dependencies
- protected frontend routes

Prepared for extension:

- external OIDC/OAuth login provider
- Entra token validation and issuer metadata integration
- token-to-user provisioning flow

## Observability

Implemented:

- structured JSON logs
- request correlation ID and trace ID propagation
- in-memory counters for approvals, rejections, and integration errors
- response time tracking
- `/api/health`, `/api/readiness`, and `/api/metrics`
- Application Insights adapter surface

Trade-off:

- metrics are process-local. For production, this should move to Prometheus/OpenTelemetry export or an Azure-native sink.

## Error handling

The API uses a central `AppError` exception type and shared exception handlers so business services can fail with consistent HTTP semantics. Validation errors remain on the FastAPI/Pydantic path, while domain-level errors surface as 4xx/5xx responses with stable `detail` messages.

## Scalability notes

The current design is intentionally lightweight, but the seams for scaling are already present:

- async database access supports higher concurrency
- messaging abstractions allow offloading work to Azure Service Bus consumers
- SAP integration logic is isolated for future background job execution
- SSE can be swapped for WebSockets or an event gateway if throughput grows

## Technical decisions and trade-offs

- PostgreSQL is the local runtime because it is fast to bootstrap with Docker and maps well to SQLAlchemy async usage.
- SQL Server readiness is addressed through generic SQLAlchemy types and documented migration cautions instead of shipping a second live runtime.
- SSE was chosen over WebSockets for simpler browser support and a faster end-to-end demo path.
- Some admin workflows are intentionally read-mostly to keep scope controlled while still showing extensibility.

