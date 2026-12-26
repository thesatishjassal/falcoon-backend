# Falcoon backend developer guide

Dec 26, 2026 · @Panvik Backend Team

Build the FastAPI backend in the ticket order below. The first milestone is a landing page loading from the real API with one coach’s data fully separated from another’s.

## Setup and rules

Read the [Falcoon backend plan](backend-plan.md) first. It holds the architecture, tables, endpoints and design patterns.

**Tools:** Python 3.12 or newer, FastAPI, Pydantic, SQLAlchemy (async), Alembic, PostgreSQL, Redis, pytest, Ruff and Docker Compose.

**Environments:** local, staging and production. Each has its own database, Redis and provider keys. Staging uses only Stripe and PayPal test mode.

### Coding rules

1. Routers handle HTTP only. Business rules go in `service.py`, and database queries go in `repository.py`.
2. Every repository method for coach data takes `coach_id` from the logged-in user, never from the request body.
3. Never call an outside service inside a database transaction.
4. Every schema change is an Alembic migration, reviewed with the code.
5. Never log passwords, tokens, card data or client notes.
6. Keep secrets in environment variables, not in Git.
7. Each pull request covers one ticket and includes its tests.

## API contract

The frontend builds its types from `/openapi.json`, so an API change must be agreed before it is merged.

| Topic | Rule |
| --- | --- |
| Dates | UTC in ISO 8601, such as `2027-01-12T18:00:00Z` |
| Time zones | IANA names, such as `Europe/London`; handles the UK clock change |
| Money | Whole pence plus currency: `4500`, `GBP` |
| Lists | `?limit=20&cursor=...`, with `next_cursor` in the response |
| Dashboard login | HTTP-only, secure cookies, plus an Origin check on every write |
| Landing page access | `X-Website-Key` header, never cookies |
| Repeat protection | `Idempotency-Key` header on booking, cancel and refund |
| Another coach’s record | Return 404, so its existence is not revealed |

### Create a booking

`POST /v1/public/bookings`

```json
{
  "session_id": "ses_123",
  "starts_at": "2027-01-12T18:00:00Z",
  "client": {
    "name": "Sarah Jones",
    "email": "sarah@example.com",
    "timezone": "Europe/London"
  },
  "payment_provider": "stripe"
}
```

Response `201`:

```json
{
  "booking_id": "bok_456",
  "booking_token": "long-random-token",
  "status": "held",
  "hold_expires_at": "2027-01-05T10:10:00Z",
  "amount_pence": 4500,
  "currency": "GBP",
  "payment": {
    "provider": "stripe",
    "client_secret": "from-stripe",
    "account_id": "coach-stripe-account"
  }
}
```

The server works out the price and end time. Ignore either value if the browser sends it. The public status endpoint must require `booking_token`.

### Errors

```json
{
  "error": {
    "code": "slot_taken",
    "message": "That time has just been booked. Please choose another.",
    "request_id": "req_789"
  }
}
```

| Status | Codes |
| --- | --- |
| 401 | `not_logged_in` |
| 403 | `product_not_active`, `key_revoked` |
| 404 | `not_found` |
| 409 | `slot_taken`, `hold_expired`, `invalid_status` |
| 422 | `validation_failed`, with a `fields` object |
| 429 | `too_many_requests`, `ai_limit_reached` |

## Tickets

Work from top to bottom. A ticket is finished only when its test passes on staging.

### Milestone 1: login, coaches and live pages

| ID | Build | Test |
| --- | --- | --- |
| BE-01 | Project, Docker, database, migrations, CI | One command starts everything; CI runs the tests |
| BE-02 | Register, email check, login, refresh, logout, password reset | A used or expired reset link fails |
| BE-03 | Coaches, roles, product access | A consultation-only coach cannot call programme endpoints |
| BE-04 | Tenant filter and row-level security | Coach A gets 404 for every coach B record |
| BE-05 | Website keys and allowed domains | A revoked key stops working at once |
| BE-06 | Sessions, pages, versions, publish on or off | Drafts never appear in the public response |
| BE-07 | Image upload with signed URLs | Wrong type or oversized files are rejected |
| BE-08 | `GET /v1/public/site` with cache | Publishing shows new content on the next load |

### Milestone 2: booking and payments

| ID | Build | Test |
| --- | --- | --- |
| BE-09 | Weekly hours, exceptions, slots | Slots stay correct across the March and October clock changes |
| BE-10 | Booking holds and overlap rule | 20 requests for one slot create one booking |
| BE-11 | Booking state machine | Illegal changes return `invalid_status` |
| BE-12 | Stripe connection for coaches | A coach with unfinished Stripe setup cannot take payments |
| BE-13 | Stripe payment and webhooks | A repeated event changes nothing; a bad signature is rejected |
| BE-14 | Hold expiry and late payment | A late payment is confirmed if the slot is free, or refunded |
| BE-15 | Cancel and refund | A double click refunds once |
| BE-16 | PayPal adapter | It passes the same tests as Stripe |

### Milestone 3: automation and pilot

| ID | Build | Test |
| --- | --- | --- |
| BE-17 | Outbox and worker with retries | Stopping the worker mid-job loses nothing |
| BE-18 | Emails and reminders | Cancelling a booking stops its reminders |
| BE-19 | Google Meet, then Zoom | If the provider fails, the booking stays confirmed and the coach is alerted |
| BE-20 | Notifications and live updates | The dashboard shows a booking without refresh |
| BE-21 | Client login and bookings | A client sees only their own bookings |
| BE-22 | Admin tools and audit log | Every admin change records who made it |
| BE-23 | Monitoring, alerts, backups | A backup is restored to staging successfully |

### Milestone 4: AI, after the pilot

| ID | Build | Test |
| --- | --- | --- |
| BE-24 | Model adapter, usage log, monthly limits | Calls stop at the limit; bookings still work |
| BE-25 | Landing page writer | Invalid output is never saved as a page |
| BE-26 | Coach assistant read tools | A prompt asking for another coach’s data returns none |
| BE-27 | Coach assistant write tools | No change happens before the coach taps Confirm |

## Quality and release

**Speed targets on staging:** 95% of public page requests under 300 ms, and 95% of slot requests under 500 ms. These exclude time spent waiting for Stripe or PayPal.

### Definition of done

- [ ] The ticket’s test is automated and passes
- [ ] Permission checks are tested, not only the success case
- [ ] The OpenAPI schema and error codes are correct
- [ ] The migration has been tested on a copy of staging data
- [ ] Another person has reviewed the code
- [ ] The frontend developer has used the endpoint on staging

### Release steps

1. Merge to main after CI passes.
2. Deploy to staging and run one full test booking.
3. Back up production, then run migrations.
4. Deploy the API and worker together.
5. Check health, error rate and webhook failures for 30 minutes.
6. Roll back the code if errors rise. Keep migrations compatible with the previous version.

### First delivery

Collect the JSON files behind the current dashboard. Turn them into API schemas, agree them with the frontend developer, and then start BE-01.
