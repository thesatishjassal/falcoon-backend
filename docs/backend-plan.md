# Falcoon backend plan: HLD, LLD and AI

Dec 26, 2026 · @Panvik Backend Team

Build one FastAPI application with PostgreSQL, split into clear modules, plus one background worker. Get real bookings and payments working first, then add AI on top of the same service code.

## High-level design (HLD)

Use a modular monolith: one application to deploy, with strict borders between modules. Microservices would add cost and failure points before there is traffic to justify them.

*Diagram: Four apps share one API, and slow work goes to a worker (Falcoon high-level design)*

Landing pages · Use a website key\
Coach dashboard · Coach login\
Client app · Client login\
Admin dashboard · Falcoon staff only\
FastAPI app: one codebase, separate modules\
Identity and coaches · Login, roles, website keys\
Catalogue and pages · Sessions, prices, page text\
Bookings · Availability, holds, states\
Payments · Stripe, PayPal, refunds\
Notifications · Email, reminders, live alerts\
AI (added after launch) · Page drafts, coach assistant\
PostgreSQL · All business data\
Redis · Job queue, cache, limits\
Background worker · Emails, meetings, AI jobs\
Outside services · Stripe, PayPal, Google Calendar and Meet, Zoom, email provider, AI model provider, file storage

- **Stack:** Python FastAPI, PostgreSQL, Redis, one worker process, Docker, Nginx. The Next.js front ends stay as they are.
- **Every coach is a tenant.** Each business table carries `coach_id`, and every query filters by it.
- **PostgreSQL is the source of truth.** Redis can be wiped without losing a booking or payment.
- **Slow work leaves the request.** Emails, meeting links and AI drafts run in the worker, so checkout stays fast.
- **Files go to object storage** (S3-compatible), uploaded directly from the browser with a signed URL.
- **Live dashboard updates** use Server-Sent Events. They are simpler than WebSockets, and the dashboard only needs to receive.

## Low-level design (LLD)

### Folder structure

Each module has the same four files, and modules call each other only through `service.py`.

```
app/
  core/            config, database, security, tenant context, events
  modules/
    identity/      router.py  service.py  repository.py  schemas.py
    catalogue/
    bookings/
    payments/
    notifications/
    ai/
  integrations/    stripe.py  paypal.py  google.py  zoom.py  email.py  llm.py
  worker/          jobs.py  outbox.py  schedules.py
  main.py
migrations/        Alembic
tests/
```

### Database tables

| Table | Key columns | Rule to enforce |
| --- | --- | --- |
| users | id, email, password\_hash, role | Email is unique |
| coaches | id, user\_id, slug, brand\_colour, timezone, status | Slug is unique |
| entitlements | coach\_id, product, active\_until | Controls which product dashboards appear |
| website\_keys | coach\_id, public\_key, allowed\_domains, revoked\_at | Safe to show in a browser |
| connections | coach\_id, provider, account\_id, encrypted\_tokens, status | One per provider per coach |
| pages | coach\_id, type, content (JSONB), version, published\_at | Keep old versions for undo |
| sessions | coach\_id, title, minutes, price\_pence, currency, active | Money is stored in whole pence |
| availability\_rules | coach\_id, weekday, start\_time, end\_time | Local time, in the coach’s timezone |
| availability\_exceptions | coach\_id, date, start\_time, end\_time, is\_blocked | Overrides the weekly rule |
| clients | coach\_id, user\_id, name, email, phone | Email is unique per coach |
| bookings | coach\_id, client\_id, session\_id, starts\_at, ends\_at, status, price\_pence, hold\_expires\_at, meeting\_url | No overlapping slots |
| payments | booking\_id, provider, provider\_ref, amount\_pence, status | provider\_ref is unique |
| webhook\_events | provider, event\_id, payload, processed\_at | (provider, event\_id) is unique |
| outbox | event\_type, payload, attempts, sent\_at | Written with the booking change |
| notifications | coach\_id, type, body, read\_at | Feeds the live alerts |
| ai\_runs | coach\_id, feature, model, tokens\_in, tokens\_out, cost, status | Feeds usage limits |
| audit\_log | coach\_id, actor, action, target, created\_at | Append only |

Stop double booking in the database, not only in code:

```sql
CREATE EXTENSION IF NOT EXISTS btree_gist;

ALTER TABLE bookings ADD CONSTRAINT no_double_booking
EXCLUDE USING gist (
  coach_id WITH =,
  tstzrange(starts_at, ends_at) WITH &&
) WHERE (status IN ('held', 'confirmed'));
```

### Main API endpoints

| Used by | Endpoint | Purpose |
| --- | --- | --- |
| Landing page | `GET /v1/public/site` | All page content for the website key |
| Landing page | `GET /v1/public/sessions/{id}/slots?from=&to=` | Free slots |
| Landing page | `POST /v1/public/bookings` | Hold a slot and start payment |
| Landing p age | `GET /v1/public/bookings/{id}` | Status for the thank-you message |
| Coach | `POST /v1/auth/register`, `/login`, `/refresh` | Accounts |
| Coach | `GET /v1/coach/today` | Dashboard home in one call |
| Coach | `GET, PUT /v1/coach/availability` | Weekly hours and exceptions |
| Coach | `POST /v1/coach/bookings/{id}/cancel` | Cancel, with optional refund |
| Coach | `POST /v1/coach/connections/{provider}/start` | Connect by logging in |
| Coach | `PATCH /v1/coach/pages/{id}` | Edit, publish or turn off a page |
| Coach | `GET /v1/coach/events` | Live updates (SSE) |
| Client | `GET /v1/client/bookings` | Own bookings and join links |
| Admin | `GET /v1/admin/coaches` | Manage coaches and products |
| Providers | `POST /v1/webhooks/{provider}` | Stripe, PayPal, Zoom events |

### Booking and payment sequence

1. The client picks a slot. The API inserts a booking as `held` for 10 minutes; if the slot is gone, the database rejects it.
2. The API creates the payment on the coach’s connected account and returns what the card form needs.
3. The client pays inside the booking modal.
4. Stripe or PayPal sends a webhook. The API checks its signature and saves the event ID, so a repeat does nothing.
5. In one transaction, the payment becomes `paid`, the booking becomes `confirmed`, and an outbox row is written.
6. The worker reads the outbox, creates the Meet or Zoom link, sends emails, schedules reminders and alerts the dashboard.
7. If nobody pays, a scheduled job marks the hold `expired` and the slot opens again.

**Booking states:** `held` moves to `confirmed` or `expired`. `confirmed` moves to `completed`, `cancelled` or `no_show`. Refunds are tracked on the payment.

> ⚠️ Confirm bookings only from the webhook, never from the browser’s success screen. If payment arrives after a hold expires, confirm it when the slot is still free; otherwise refund it automatically.

## Design patterns

Use these eight, each for a specific problem.

| Pattern | Where | Problem it solves |
| --- | --- | --- |
| Service layer | Every module | Dashboard, landing page and AI all follow the same rules |
| Repository | Database access | The `coach_id` filter lives in one place |
| Adapter | Stripe, PayPal, Meet, Zoom, AI models | Each provider sits behind one common interface |
| Factory | Choosing a provider | Picks the adapter from the coach’s connections |
| State machine | Bookings, payments | Blocks illegal changes, such as expired to completed |
| Transactional outbox | Emails, meeting links, alerts | No confirmed booking loses its email after a crash |
| Idempotency key | Bookings, webhooks, refunds | A double click or repeat webhook acts once |
| Circuit breaker | Outside services | A Zoom or AI outage does not stop checkout |

The payment adapter shows the idea:

```python
from typing import Protocol

class PaymentProvider(Protocol):
    async def create_payment(self, booking, account_id: str, idempotency_key: str): ...
    async def refund(self, payment, amount_pence: int, idempotency_key: str): ...
    def verify_webhook(self, body: bytes, headers: dict): ...

PROVIDERS: dict[str, PaymentProvider] = {
    "stripe": StripeProvider(),
    "paypal": PayPalProvider(),
}
```

## Where AI fits

Start with the landing page writer. It saves Falcoon time on every new coach, and a person checks its work before anything goes live.

| Order | Feature | Where it appears | What it may do |
| --- | --- | --- | --- |
| 1 | Landing page writer | Admin, after onboarding | Turn a coach’s answers into draft page JSON |
| 2 | Quick writer | Coach dashboard | Draft session descriptions, FAQs and follow-ups |
| 3 | Coach assistant | Coach dashboard | Answer “who is booked today?” and propose changes |
| 4 | Weekly summary | Coach email and dashboard | Explain bookings, income and no-shows |
| 5 | Booking helper | Landing page | Answer from the coach’s FAQs and suggest a session |

Features 1, 2 and 4 are single AI calls. Only 3 and 5 are true agents that choose tools.

### How the coach assistant works

1. The coach types “Block Friday afternoon”.
2. The API loads the coach from the login, never from the message.
3. The model picks a tool from a fixed list, such as `block_time`.
4. The API validates the inputs and shows a card: “Block Friday 1pm to 6pm?”
5. The coach taps Confirm, and the normal bookings service makes the change.
6. The run, its cost and the action are saved in `ai_runs` and `audit_log`.

| Tool | Type | Needs confirmation |
| --- | --- | --- |
| `list_bookings`, `get_income`, `find_free_slots` | Read | No |
| `block_time`, `change_price`, `cancel_booking` | Write | Yes |
| `draft_message` | Draft | Coach sends it |

### AI rules

- **No direct database access.** Tools call the service layer, so permissions always apply.
- **No refunds or payouts by AI.**
- **Structured output only.** Check page drafts against a schema before saving them.
- **Treat client text as data.** A note saying “ignore your rules” must have no effect.
- **Set a monthly limit per coach** and block new runs when it is reached.
- **Bookings must work with AI switched off.**
- **Test before each prompt change** against a saved set of real questions.

## Security and UK data protection

The biggest risk is one coach seeing another coach’s clients, so protect against it twice: in the repository code and with PostgreSQL row-level security.

- **Website key:** it is public. It can read published content and create a booking, nothing else. Rate-limit it; a domain check helps but can be faked outside a browser.
- **Provider logins:** coaches connect Stripe, Google and Zoom by logging in. Encrypt stored tokens and never send them to the browser.
- **Card details:** use Stripe’s own card field, so card numbers never reach Falcoon’s server.
- **Login:** short access tokens, refresh tokens in secure HTTP-only cookies, and two-step login for admins.
- **Health information:** a client’s notes may reveal a health condition, which UK GDPR gives extra protection. Collect little, limit who sees it and keep it out of AI prompts by default.
- **Before launch:** get data processing agreements, the privacy notice and data storage location reviewed by a UK data protection adviser.
- **Backups:** back up daily to a different provider or region, and test a restore every month.

## Scaling path

Move to the next stage when you see its signal, not at a set number of coaches.

| Stage | Setup | Signal to move on |
| --- | --- | --- |
| 1. Launch | One VPS running API, worker, PostgreSQL and Redis | Real payments are flowing |
| 2. Safer | Managed PostgreSQL, separate from the app server | API CPU or response time stays high |
| 3. Wider | Two or more API servers behind a load balancer, more workers | Database reads become the slow part |
| 4. Bigger | Read replica, connection pooling, separate AI worker queue | One module needs its own release or scaling |
| 5. Split | Move only that module into its own service |  |

Three choices now make this possible later:

- Keep the API stateless, with no sessions or files on its disk.
- Cache public page content and clear it on publish. Always check slots live when booking.
- Index `bookings (coach_id, starts_at)` and use page limits on every list.

## Build order

Finish each phase’s test before starting the next.

| Phase | Build | Done when |
| --- | --- | --- |
| 1. Foundation | Project, migrations, login, coaches, website keys, tenant tests | Coach A gets an error when asking for coach B’s data |
| 2. Pages | Sessions, page content, image upload, public site endpoint | A landing page loads from the API instead of JSON |
| 3. Booking | Availability, slots, holds | Two people booking one slot at once gives one booking |
| 4. Payments | Stripe connection, webhooks, refunds, then PayPal | The same webhook sent twice confirms one booking |
| 5. Automation | Outbox, worker, emails, Meet, Zoom, reminders, live alerts | A crash after payment still sends the email |
| 6. Pilot | Monitoring, backups, admin tools, one real coach | A real client books, pays and joins a call |
| 7. AI | Landing page writer, quick writer, then coach assistant | Drafts pass the test set and costs stay in limit |
| 8. More products | Programmes, then digital products | They reuse the payments and client modules |

**Start now, in parallel:** apply for Google app verification, Zoom app review, Stripe Connect and PayPal partner access. These approvals are outside Falcoon’s control and can delay launch.

### First tasks

- [ ] Freeze the JSON shapes the dashboard uses now and turn them into API schemas
- [ ] Create the FastAPI project with Docker, PostgreSQL and Alembic
- [ ] Build register, login and refresh
- [ ] Add `coaches`, `website_keys` and `entitlements`
- [ ] Write the coach A and coach B isolation test
- [ ] Connect the dashboard login to the real API

## Open decisions

| Decision | Suggested choice |
| --- | --- |
| Who receives client payments? | The coach, directly in their own Stripe or PayPal account |
| Does Falcoon take a fee per booking? | No fee at launch; keep the monthly plan simple |
| Which meeting tool comes first? | Google Meet, then Zoom |
| Who sends the emails? | Falcoon’s domain, with the coach’s name and reply-to address |
| What AI limit does the £19 plan include? | Set it after measuring real cost in the pilot |
