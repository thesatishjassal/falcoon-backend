# Progress

Status: To do, In progress, Needs live test, Blocked or Done.

| Ticket | Build | Status | Notes |
| --- | --- | --- | --- |
| BE-01 | Project, Docker, database, migrations, CI | Needs live test | FastAPI, Compose services, role setup and reviewed static migration are present. Offline migration compilation, Ruff, and unit tests pass; Docker engine/PostgreSQL are unavailable here, so no empty-database migration or full-stack run was possible. |
| BE-02 | Register, email check, login, refresh, logout, password reset | Needs live test | Flows and fake email adapter are implemented; PostgreSQL workflow tests are not yet run. |
| BE-03 | Coaches, roles, product access | Needs live test | Coach registration creates a consultations entitlement; admin/private route permissions are present. |
| BE-04 | Tenant filter and row-level security | Needs live test | Tenant-aware repository filters and forced RLS are in the migration; cross-tenant PostgreSQL test is still required. |
| BE-05 | Website keys and allowed domains | Needs live test | Hashed keys, domain validation, coach list/revoke, and public-key checks are implemented; PostgreSQL revocation test is still required. |
| BE-06 | Sessions, pages, versions, publish on or off | 501 stub | Schemas and coach permission checks are present; routes return `not_implemented`. |
| BE-07 | Image upload with signed URLs | 501 stub | Storage interface and fake adapter exist; upload route is not implemented. |
| BE-08 | `GET /v1/public/site` with cache | 501 stub | Website-key permission check is enforced; site response is not implemented. |
| BE-09 | Weekly hours, exceptions, slots | 501 stub | Availability schemas and routes exist. |
| BE-10 | Booking holds and overlap rule | 501 stub | PostgreSQL exclusion constraint exists; booking endpoint and live contention test remain. |
| BE-11 | Booking state machine | 501 stub | |
| BE-12 | Stripe connection for coaches | 501 stub | |
| BE-13 | Stripe payment and webhooks | 501 stub | Fake Stripe adapter exists; webhook endpoint remains a stub. |
| BE-14 | Hold expiry and late payment | Partial | Worker hold-expiry job exists; payment reconciliation is not implemented. |
| BE-15 | Cancel and refund | 501 stub | |
| BE-16 | PayPal adapter | 501 stub | Fake PayPal adapter exists; live workflow remains a stub. |
| BE-17 | Outbox and worker with retries | Partial | Worker claims outbox jobs and retries unsupported/failed handlers; only fake email dispatch is registered. |
| BE-18 | Emails and reminders | Partial | Fake email sender exists; scheduling/reminder workflows are not implemented. |
| BE-19 | Google Meet, then Zoom | 501 stub | Fake meeting adapters exist. |
| BE-20 | Notifications and live updates | 501 stub | |
| BE-21 | Client login and bookings | 501 stub | |
| BE-22 | Admin tools and audit log | 501 stub | |
| BE-23 | Monitoring, alerts, backups | To do | |
| BE-24 | Model adapter, usage log, monthly limits | 501 stub | Fake AI adapter exists. |
| BE-25 | Landing page writer | 501 stub | |
| BE-26 | Coach assistant read tools | 501 stub | |
| BE-27 | Coach assistant write tools | 501 stub | |

## Decisions needed

- Can Falcoon's Stripe platform country connect UK coaches? Needed before BE-12.
- What are the cancellation and refund terms? Needed before BE-15.

## Problems found

The host has Docker Toolbox but its Docker engine is unavailable, and no local `psql` executable is installed. Real PostgreSQL migration and integration tests must run on a host with Docker/PostgreSQL.
