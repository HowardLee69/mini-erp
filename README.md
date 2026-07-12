# mini-erp

A minimal multi-module operations system for a small manufacturing company (fragrance/essential-oil
products, used here as the running example) — CRM + Order-to-Cash (ERP) + lightweight MES batch
tracking, wired together with event-driven integration and a natural-language query layer over the
live data.

## What this demonstrates

- **Enterprise system data modeling & integration** — CRM/ERP/MES-lite entities in one schema,
  event-driven webhook integration, idempotent callback handling, and a lightweight transactional
  outbox for cross-module side effects.
- **FastAPI RESTful API design integrated with an LLM** — layered architecture (routes → domain
  services → repositories → infra), and a natural-language-to-SQL query endpoint backed by an LLM,
  with the LLM's output treated as untrusted input.
- **Correctness under concurrency and partial failure** — race-safe stock deduction and lead
  conversion via single atomic `UPDATE ... WHERE` statements (no check-then-act), idempotent
  payment webhooks via `INSERT ... ON CONFLICT`, and an idempotent outbox dispatcher that survives
  retries without double-creating work.
- **Defense in depth for AI-generated SQL** — the natural-language query endpoint is restricted to
  a dedicated Postgres role that physically cannot write, on top of application-level statement
  filtering. Verified in testing that a data-modifying CTE bypasses the app-level filter but is
  still rejected by the database itself.

## Architecture

```
HTTP
  ┌──────────────────────────────────────────────────────────────────┐
  │ routers/*  [L1 edge]   FastAPI endpoints, Pydantic request/response │
  │            pure CRUD → calls repositories directly                  │
  │            has business rules → calls services                     │
  └───────────────────────────┬──────────────────────────────────────┘
                              │
  ┌───────────────────────────▼──────────────────────────────────────┐
  │ services/* [L2 domain]  business rules + cross-module coordination │
  │   orders.py       place_order: atomic stock check + price snapshot │
  │   leads.py        convert_lead: atomic race-safe conversion        │
  │   payments.py     idempotent webhook → marks order paid            │
  │   production.py   R-5 outbox dispatch (idempotent, all-or-nothing) │
  │   reconciliation.py  payments vs orders → matched/under/over/orphan│
  │   ai.py           NL question → LLM → soft validation → RO execute │
  └───────────────────────────┬──────────────────────────────────────┘
                              │
  ┌───────────────────────────▼──────────────────────────────────────┐
  │ repositories/*  [L3 data]  DB access only, no business rules       │
  └───────────────────────────┬──────────────────────────────────────┘
                              │
  ┌───────────────────────────▼──────────────────────────────────────┐
  │ infra/*  [L4]  db.py: rw_engine (app) + ro_engine (AI, read-only   │
  │                        Postgres role — hard boundary)              │
  │                llm.py: LLMClient interface + OpenRouter impl       │
  └────────────────────────────────────────────────────────────────────┘
```

**R-5 integration flow** (order → production): placing a `custom=true` order writes an
`integration_logs` row (`pending`) in the *same transaction* as the order. After commit, the
dispatcher runs immediately in-process, creates one `production_batches` row per order item, and
flips the log to `success`/`failed`. A downstream failure never rolls back the order — the order is
already durably committed by the time dispatch runs. The dispatch function is idempotent (checks
whether batches already exist for the order) so a retry can never double-create work.

**R-6 query flow** (natural language → data): a question goes to an LLM (`LLMClient` interface —
swappable for tests) which returns SQL. That SQL passes a soft filter (single statement, must start
with `SELECT`/`WITH`) and then runs on a Postgres role (`mini_erp_ro`) that only has `SELECT`
granted. The soft filter is a convenience, not the real defense — the role's DB-level permissions
are what actually stop a malicious or hallucinated write, even one smuggled inside a syntactically
valid `WITH ... AS (DELETE ...)` CTE.

## How to run

```bash
# 1. Python env
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Postgres — two databases + one cluster-level role (once per machine)
createdb mini_erp
createdb mini_erp_test
psql -d mini_erp -f scripts/setup_roles.sql

# 3. Create tables, then grant the read-only role (must run in this order —
#    GRANT ON ALL TABLES only covers tables that exist at the moment it runs)
python -c "from app.infra.db import rw_engine; from app.models import Base; Base.metadata.create_all(rw_engine)"
psql -d mini_erp -f scripts/grant_ro.sql

# 4. .env
cp .env.example .env   # fill in your OS username for DATABASE_URL (see "Connection &
                        # authentication" below); fill OPENROUTER_API_KEY if you want /nl-query
                        # to work for real

# 5. Seed demo data (fragrance-company scenario: paid/pending/underpaid orders, traceable batches)
python scripts/seed.py

# 6. Run
uvicorn app.main:app --reload
# → http://localhost:8000/docs

# 7. Test (uses mini_erp_test, not mini_erp — repeats steps 2-3 for the test DB
#    the first time: createdb mini_erp_test already done above; grant step is
#    handled automatically by the test fixtures)
python -m pytest
```

## Connection & authentication

The app uses two different Postgres connections, and they authenticate two different ways —
this is deliberate, not an inconsistency:

- **RW (`DATABASE_URL`) connects over the local Unix socket using peer auth.** No password: Postgres
  trusts the connection because the OS user making it matches a Postgres role of the same name. On a
  typical local Postgres install, that role already exists (the account that installed/initialized
  Postgres gets one) — this repo doesn't create it, it just relies on it. That's why the connection
  string in `.env.example` has no host and no password — just
  `postgresql+psycopg://<your-os-username>@/mini_erp`. This only works for whoever is running the
  process locally; it's a local-dev convenience, not something that would work unmodified against a
  remote Postgres.
- **RO (`DATABASE_URL_RO`, `mini_erp_ro`) connects over TCP (`localhost`) with a password.** This
  role isn't tied to any OS user — it's an application-level identity that exists purely to enforce
  the read-only boundary for `/nl-query` (see "Defense in depth for AI-generated SQL" above),
  regardless of which OS user happens to be running the server. TCP + password is the right shape
  for a role like that: it should authenticate the same way no matter who starts the process.
- Tests never read `.env` — `tests/conftest.py` builds its own RW connection from
  `getpass.getuser()` (same peer-auth reasoning as above, so tests work on a fresh machine without
  editing any file) and can be overridden entirely via `TEST_DATABASE_URL` /
  `TEST_DATABASE_URL_RO` env vars (e.g. for CI, where the runner's OS user won't match anyone's
  laptop).

## Design decisions

- **409 vs 422 is a deliberate split, not FastAPI defaults.** 422 means the request itself is
  malformed (duplicate `product_id` in one order). 409 means the request is well-formed but
  conflicts with the resource's *current state* (stock ran out between page-load and submit; a
  lead was already converted). Conflating the two would make client-side error handling ambiguous.
- **Outbox dispatch runs post-commit, in-process, not via a message queue.** The reasoning: "the
  sale is a business fact and shouldn't be rolled back by an unrelated downstream failure" — so the
  order commit and the production-batch dispatch are deliberately two separate transactions. This
  earns an upgrade to a real queue only when dispatch needs retries with backoff or starts slowing
  down the request path; at this scale, a single retry endpoint (`POST
  /integration-logs/{id}/retry`) covers the failure case.
- **`reconciliation_records` is its own table, not a column on `orders`.** Reconciliation output is
  *derived* information (recomputed from payments + orders), not a ledger fact — and a single order
  can have zero, one, or many payments, so a one-to-one column doesn't fit. The job clears and
  rewrites the whole table every run rather than trying to update rows incrementally.
- **`supplier_batches.material_name` is free text, not a foreign key to a materials master table.**
  A master table without real validation behind it just relocates the same synonym/typo problem
  (and adds a real cleanup cost later: fixing one FK reference is cheap, cleaning up a whole table
  of inconsistent free-text strings after the fact is not). Accepted for this scope.
- **No `opportunities`/sales-pipeline table.** This business doesn't run multiple parallel deals per
  account, so a full CRM pipeline model solves a problem this company doesn't have. `leads.status`
  is a thin funnel instead. Tradeoff accepted: the NL-query layer can't answer pipeline-value
  questions.
- **Auth is out of scope for this MVP.** There's no login, no roles beyond the one DB-level
  read-only role for AI queries. This is a demo of the domain modeling and integration patterns, not
  a production-ready deployment — noted explicitly rather than silently assumed.
- **Concurrency safety is proven by the write pattern, not by a concurrent test.** Stock deduction
  and lead conversion use single atomic `UPDATE ... WHERE <condition>` statements — the database
  guarantees the race can't happen, regardless of how many requests arrive at once. No test spins up
  real concurrent requests to *demonstrate* this: a simulated concurrency test using threads carries
  real flakiness risk and doesn't add proof beyond what the SQL itself already guarantees. Real
  load/concurrency testing is the right next step before this schema serves real traffic.
- **Validation errors are unified to 422, including cases that could arguably be 400.** FastAPI's
  own request-parsing failures (malformed JSON, wrong field types) are already 422 by default; rather
  than introduce a second status code for app-level validation failures that are conceptually the
  same thing ("this request doesn't parse into something processable"), every validation failure —
  ours or FastAPI's — returns 422. One status code for callers to check, instead of two that mean the
  same thing.
- **The read-only AI role is the actual security boundary, not the SQL string filter.** The
  application-level check (single statement, must start with `SELECT`/`WITH`) is convenience, not
  the defense. Verified directly: a `WITH x AS (DELETE FROM products RETURNING *) SELECT * FROM x`
  payload passes the string filter (it does start with `WITH`) but is rejected by Postgres with
  `permission denied` because the `mini_erp_ro` role has no write grants — defense in depth, not
  defense in one place.

## Scope notes

Out of scope for this 1-day build: authentication/RBAC, Alembic migrations, Docker, a real payment
gateway integration (webhook payload is mocked), a real job scheduler (the reconciliation job is a
manually/cron-invoked CLI), RAG, and load/concurrency testing (see design decisions above).
`contacts` exists in the schema (mirrors the CRM entity model) but isn't exercised by any endpoint
or the seed script in this slice.

## Publish checklist

- [x] `.env` is gitignored, not committed; `.env.example` has placeholder values only.
- [x] No hardcoded credentials in source.
- [x] No internal/local paths referenced in this README or code comments.
