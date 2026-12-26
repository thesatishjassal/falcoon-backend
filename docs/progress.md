# Progress

Status: To do, In progress, Needs live test, Blocked or Done.

| Ticket | Build | Status | Notes |
| --- | --- | --- | --- |
| BE-01 | Project, Docker, database, migrations, CI | Blocked | API tests, Ruff, migration SQL generation and Compose config pass. Full stack startup needs a reachable Docker engine; this machine's Docker Toolbox engine is unavailable. |
| BE-02 | Register, email check, login, refresh, logout, password reset | To do | |
| BE-03 | Coaches, roles, product access | To do | |
| BE-04 | Tenant filter and row-level security | To do | |
| BE-05 | Website keys and allowed domains | To do | |
| BE-06 | Sessions, pages, versions, publish on or off | To do | |
| BE-07 | Image upload with signed URLs | To do | |
| BE-08 | `GET /v1/public/site` with cache | To do | |
| BE-09 | Weekly hours, exceptions, slots | To do | |
| BE-10 | Booking holds and overlap rule | To do | |
| BE-11 | Booking state machine | To do | |
| BE-12 | Stripe connection for coaches | To do | |
| BE-13 | Stripe payment and webhooks | To do | |
| BE-14 | Hold expiry and late payment | To do | |
| BE-15 | Cancel and refund | To do | |
| BE-16 | PayPal adapter | To do | |
| BE-17 | Outbox and worker with retries | To do | |
| BE-18 | Emails and reminders | To do | |
| BE-19 | Google Meet, then Zoom | To do | |
| BE-20 | Notifications and live updates | To do | |
| BE-21 | Client login and bookings | To do | |
| BE-22 | Admin tools and audit log | To do | |
| BE-23 | Monitoring, alerts, backups | To do | |
| BE-24 | Model adapter, usage log, monthly limits | To do | |
| BE-25 | Landing page writer | To do | |
| BE-26 | Coach assistant read tools | To do | |
| BE-27 | Coach assistant write tools | To do | |

## Decisions needed

- Can Falcoon's Stripe platform country connect UK coaches? Needed before BE-12.
- What are the cancellation and refund terms? Needed before BE-15.

## Problems found

None yet.
