# mini-erp dashboard

A React + TypeScript admin dashboard for the [mini-erp](../README.md) backend — customer, order,
and product management, plus a transparent natural-language query page over live data.

## What this demonstrates

- **React + TypeScript SPA fundamentals** — client-side routing (React Router), typed API contracts
  matching the backend's Pydantic schemas (including `Decimal` fields serialized as strings), and
  a component tree organized by role (`api/` / `pages/` / `components/` / `types/`).
- **Server state via React Query, not ad-hoc `useState`/`useEffect`** — reads (`useQuery`) and
  writes (`useMutation`) share `queryKey` conventions so a successful mutation invalidates the
  right cached list and the UI refetches automatically, with no manual state-syncing code.
- **Real error-path handling, not just the happy path** — a centralized `fetch` client that treats
  non-2xx responses as errors (fetch doesn't do this itself), a 422 field-error parser that reads
  FastAPI/Pydantic's `{detail: [{loc, msg}]}` shape, and a form flow that was fixed mid-build after
  live testing showed the naive version silently created empty-name records instead of triggering
  validation (see Design decisions #5).
- **UI driven by an unpredictable API shape** — the AI query page renders a results table whose
  columns aren't known until the response arrives (they depend on whatever SQL the LLM generated),
  handling `null` cells and empty result sets without hardcoding a schema.
- **Full business-process coverage, not just CRUD reads** — order placement with live stock
  validation, an idempotent payment-webhook demo (same `gateway_txn_id` twice → `ok` then
  `duplicate`), offline batch-job reconciliation results, MES-style supplier→production
  traceability, and CRM lead-to-customer conversion — each wired to the backend's actual business
  rules (409 on insufficient stock, 409 on re-converting a lead, etc.), not just its happy path.

## Architecture

```
dashboard/src/
  api/client.ts   # centralized fetch: base URL from env, res.ok check, JSON parse, ApiError,
                  #   formatErrorDetail (handles both FastAPI 422-array and plain-string detail shapes)
  api/*.ts        # per-resource calls: customers, orders, products, leads, suppliers, production,
                  #   reconciliation, integrationLogs, webhooks, ai
  pages/          # one page per resource, plus detail pages (OrderDetailPage, ProductionDetailPage,
                  #   CustomerDetailPage) and list+form pages (Customers/Orders/Products/Leads/Suppliers)
  components/     # Sidebar / Loading / ErrorBox
  types/          # one file per resource, mirrors the backend's Pydantic schemas
  App.tsx         # QueryClientProvider + BrowserRouter + layout + routes
```

## How to run

**Backend** (from `units/biz1/build/`, see [backend README](../README.md) for full setup):

```bash
../.venv/bin/python -m uvicorn app.main:app --reload --port 8001
../.venv/bin/python scripts/seed.py   # first run only — seeds 3 customers / 3 orders / 4 products
../.venv/bin/python -m app.jobs.reconcile   # offline batch job — Reconciliation page is empty without this
```

**Frontend** (from `units/biz1/build/dashboard/`):

```bash
cp .env.example .env   # VITE_API_BASE_URL=http://localhost:8001
npm install
npm run dev             # http://localhost:5173 — CORS on the backend only allows this exact origin
```

**Checks:**

```bash
npx tsc -b --noEmit   # typecheck
npm run lint           # eslint
npm run build           # production build → dist/
```

There's no frontend automated test suite (out of scope for this build) — correctness was verified
by typechecking, linting, and driving every page against the live backend (including the two error
paths: a validation-rejected customer and a query the AI layer refuses to run).

## Design decisions

1. **API layer centralized in `api/client.ts`** — every resource module calls the same `get`/`post`
   helpers, so the `res.ok` check, JSON parsing, and the `ApiError(status, body)` shape used for
   422 handling only exist in one place instead of being copy-pasted into every `queryFn`.

2. **React Query over local state for anything that comes from the server** — `queryKey` is the
   contract: `CustomersPage`'s list query and `OrdersPage`'s customer-lookup query both use
   `['customers']`, so they share one cache entry instead of double-fetching, and a successful
   `createCustomer` mutation calls `invalidateQueries(['customers'])` to refresh the list rather
   than manually splicing the new row into state.

3. **Client-side join for orders → customer names** — `/orders` only returns `customer_id`; the
   customer's name lives in a separate resource. Rather than have the backend join, `OrdersPage`
   builds an `id → name` `Map` from the already-fetched customers list and looks up each row,
   falling back to `#<id>` (not `undefined`) if a customer can't be found.

4. **AI results page renders columns it doesn't know ahead of time** — the natural-language query
   endpoint can return arbitrary SQL results, so the table takes its headers from
   `Object.keys(rows[0])` at render time instead of a fixed column list, and `answer` /
   `sql` / `rows` are rendered independently (a multi-row query has `answer: null` but still needs
   its table shown; a single-value query has both).

5. **Omit blank fields from the request instead of sending them as `""`** — found via live testing
   (not by reading the spec): Pydantic's `name: str` accepts an empty string as valid, so submitting
   the "add customer" form with a blank name returned `201` and created a garbage record instead of
   the expected `422`. The fix lives in `api/customers.ts`: when the name is blank, the key is left
   out of the request body entirely, so the backend's real "field required" check fires and the
   existing 422 parser handles it — no client-side validation duplicating the backend's rules.

6. **Sidebar + flexbox layout, no UI framework** — `<Sidebar>` (fixed width) + `<main flex:1>`
   covers the whole app; styling is plain CSS in `index.css`, deliberately plain per the brief
   (clean and professional, not decorative).

7. **One error-detail parser for two incompatible 422 shapes** — FastAPI's `detail` field is an
   array of `{loc, msg}` when Pydantic body validation fails, but a bare string when a route raises
   `HTTPException(422, "some string")` for a business-rule check (e.g. a duplicate product id in an
   order). `formatErrorDetail()` in `api/client.ts` handles both and is shared by every form
   (customers, orders, products) instead of each page re-solving the same parsing problem.

8. **Idempotency is demonstrated, not just implemented** — the "simulate payment" button on the
   order detail page sends a fixed `gateway_txn_id` derived from the order id (`demo-pay-{id}`)
   rather than a random one, so clicking it twice is a real idempotency test: first click records
   the payment, second click gets back `{status: "duplicate"}` from the same webhook endpoint the
   real payment gateway would call.

9. **Reconciliation and integration logs share a page, not a sidebar entry each** — both are
   read-mostly ops/monitoring views over data the UI itself doesn't generate in real time
   (reconciliation is an offline batch job; integration logs are a dispatch audit trail), so they're
   grouped under one `/reconciliation` route with a section divider instead of adding two more
   nav items for what's really one "ops health" concern.
