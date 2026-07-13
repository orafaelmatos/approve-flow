# Database Notes

## PostgreSQL today, SQL Server tomorrow

ProcureFlow runs locally on PostgreSQL but is modeled to remain portable to SQL Server with a few cautions:

- UUIDs are stored as strings rather than database-native UUID types to avoid dialect divergence.
- JSON columns are implemented with SQLAlchemy generic `JSON`. PostgreSQL can optimize further with `JSONB`, but this project avoids coupling the schema to that type.
- enums are stored as strings rather than native enum types to simplify migrations across engines.

## Types that need attention

- `Numeric(12, 2)` should be reviewed when moving large enterprise spend totals or multi-currency rounding rules.
- datetime handling should remain UTC across both dialects.
- SQL Server may require more explicit index and collation reviews for `LIKE`/search behavior.

## Migrations

- Alembic is configured in `apps/api/alembic`.
- A baseline migration creates the core workflow tables and key indexes.
- In production, avoid relying on `create_all`; use migrations as the single schema authority.

## Indexes included

The project adds request indexes for:

- `status`
- `requester_id`
- `department`
- `cost_center`
- `created_at`
- `current_approval_level`

Additional indexes exist for:

- `users.email`
- `users.role`
- `approval_rules.code`
- `approval_steps.purchase_request_id`
- `approval_steps.approver_id`
- `integration_events.status`

## Query patterns

The API primarily queries:

- paginated request lists with optional filters
- pending approval queue by approver
- dashboard aggregates by status and department
- recent audit history
- integration events by status

## Connection pool

The async engine uses `pool_pre_ping=True` to reduce stale connection issues. For Azure deployments, pool size and recycle settings should be tuned explicitly according to container concurrency and database SKU.

## Pagination and optimization

- request list endpoints use `offset/limit`, which is acceptable for demo-scale datasets.
- for larger installations, keyset pagination is the next recommended step.
- N+1 concerns are partially handled with `selectinload` for request details and approval steps.

