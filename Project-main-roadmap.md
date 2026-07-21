# BizPilot AI — Full Project Specification & Roadmap

> **Purpose of this document**: This is the single source of truth for BizPilot AI. It is written so that a human developer OR an AI coding agent (e.g. Claude Code, Cursor, etc.) can read this file top to bottom and understand the entire project — vision, architecture, data model, agent design, integrations, security, and the exact build order — without needing extra context.

**Tagline**: "One AI employee for every small business."

**One-line pitch**: BizPilot AI is a Business Operating System for Bangladeshi SMEs — it connects to a business's existing tools (Facebook Page, WhatsApp, POS, Excel, bKash, Nagad) and gives the owner a single AI chat interface that answers "How is my business today?" with real numbers, and proactively runs sales, inventory, marketing, accounting, procurement, and HR tasks through specialized AI agents.

---

## 1. Problem Statement

95% of Bangladeshi SMEs run their business across disconnected tools:

- Facebook Page (customer messages, orders)
- WhatsApp Business
- Gmail
- Excel / Google Sheets
- bKash / Nagad (payments)
- POS software
- Manual inventory tracking

Owners spend 3–4 hours/day manually checking sales, writing invoices, following up with customers, checking stock, calling suppliers, and managing staff — work that should be automatable.

**Core insight (important — do not lose this while building)**: The hardest part of this product is NOT the AI model. It is **data integration**. If sales, inventory, payment, and customer data don't reliably flow into the system, AI analysis is worthless. Architecture decisions should prioritize a robust, extensible data-ingestion layer over adding more AI agents.

**Definition of MVP success**: 10 real business owners save at least 1 hour/day using the product. Everything else is secondary until this is true.

---

## 2. High-Level Architecture

```
                    Next.js Dashboard (Frontend)
                              │
                        FastAPI Backend
                              │
              ---------------------------------
              Agent Orchestrator (LangGraph)
              ---------------------------------
                    │                    │
                Memory (Postgres)     RAG (Qdrant)
                              │
                        Tool / Connector Layer
      ────────────────────────────────────────────────
      Facebook Graph API | WhatsApp Cloud API | bKash |
      Nagad | POS Webhooks | Excel/CSV Import | Gmail |
      Google Sheets | SMS Gateway
```

**Design rule**: Agents never talk to Facebook/bKash/POS APIs directly. Everything passes through the **Connector Layer**, which normalizes every external source into one internal schema (see Section 5). This keeps agent logic stable even as integrations are added, removed, or change their APIs.

---

## 3. Tech Stack (Free-tier-first, upgrade path included)

| Layer | MVP Choice (Free tier) | Production upgrade path |
|---|---|---|
| Frontend | Next.js on Vercel (free tier) | Vercel Pro |
| Backend | FastAPI on Railway/Render (free tier) | Railway Pro / dedicated VM |
| LLM | Groq (Llama free tier) or Gemini free tier | Claude / GPT-4 class model for production quality reasoning |
| Agent orchestration | LangGraph (open source) | Same, add LangSmith/LangFuse for observability |
| Relational DB | Supabase (Postgres + Auth + Row Level Security) | Supabase Pro / managed Postgres |
| Vector DB (RAG/memory) | Qdrant Cloud free tier | Qdrant paid cluster |
| Background jobs / cron | Supabase Edge Functions, Upstash QStash | Dedicated worker queue (Celery/Redis) |
| Secrets management | Doppler free tier / Supabase Vault | Same, enforced org-wide |
| WhatsApp | Meta Cloud API (1,000 free conversations/month) | Paid conversations at scale |
| Facebook | Graph API (free, but needs App Review for production use) | Same |
| Payments | bKash/Nagad sandbox (free for dev) | Signed merchant agreement (paid, requires registered company) |
| Observability | Free tier LangFuse | Paid LangFuse / Datadog |
| SMS | Local provider trial credits (e.g. Bulk SMS BD) | Paid SMS credits |

**Honest note**: MVP (Phase 0–1 below) is realistically buildable at ~$0 cash cost using your own time. Real production integrations (Facebook App Review, WhatsApp Business verification, bKash/Nagad merchant agreements) require a **registered business entity** and are not fully free — budget for this once you have paying pilot customers.

---

## 4. AI Agent Architecture

There is no single "AI chatbot." There is an **Orchestrator** that routes owner requests to specialized agents, each with a narrow, scoped toolset.

| Agent | Responsibility | Tools it's allowed to call | Can it move money/data on its own? |
|---|---|---|---|
| **CEO Agent** (orchestrator) | Understands the owner's question, routes to the right sub-agent, synthesizes final answer | Read-only aggregate queries across all data | No |
| **Sales Agent** | Daily/weekly sales summary, repeat customer detection, offer suggestions | Read orders, customers | No |
| **Inventory Agent** | Stock level tracking, low-stock alerts, demand forecast | Read inventory, products | No |
| **Marketing Agent** | Facebook/Ads data analysis, campaign & caption generation | Read Facebook insights, write draft posts (not auto-publish) | No — draft only, owner approves publish |
| **Customer Support Agent** | Auto-reply to Messenger/WhatsApp/website chat within defined rules | Read/write messages via WhatsApp & Facebook connectors | Limited — pre-approved reply templates only, escalate anything unusual to owner |
| **Accounting Agent** | Expense/income tracking, profit, cash flow | Read transactions, expenses | No |
| **Procurement Agent** | Compare suppliers, draft purchase orders | Read supplier data, draft PO | **No — requires owner approval before PO is sent** |
| **HR Agent** | Leave, salary, attendance, recruitment tracking | Read/write employee records | No — payroll actions require owner approval |

### Golden rule for every agent
**Any action that moves money, sends an external message on the owner's behalf, or commits to a supplier/customer must go through a human-approval step.** Agents propose, owners approve, then the action executes. This was already correctly in your original workflow diagram (Owner Approval step) — keep it as a hard architectural constraint, not just a UI nicety.

### Agent memory
- Long-term facts ("Never buy from ABC Supplier") stored in Postgres as structured `agent_memory` records tied to `business_id`, retrieved via RAG (Qdrant) when relevant.
- Short-term conversation state handled by LangGraph's state graph, not by stuffing full history into every prompt.

---

## 5. Data Model (Core Schema)

All connectors normalize into these tables. `tenant_id` (= `business_id`) is on every table and enforced via Postgres Row Level Security so one business can never see another's data.

```
businesses(id, name, owner_id, plan, created_at)
users(id, business_id, role, email, phone)
employees(id, business_id, name, role, salary, status)
customers(id, business_id, name, phone, segment, lifetime_value)
products(id, business_id, name, sku, stock_qty, reorder_level, unit_cost)
orders(id, business_id, customer_id, source, status, total, created_at)
order_items(id, order_id, product_id, qty, price)
payments(id, business_id, order_id, method[bkash/nagad/cash], amount, status)
expenses(id, business_id, category, amount, date, note)
invoices(id, business_id, order_id, pdf_url, sent_via, sent_at)
suppliers(id, business_id, name, contact, reliability_score)
purchase_orders(id, business_id, supplier_id, status, total, approved_by)
ai_conversations(id, business_id, user_id, agent, messages_json, created_at)
agent_memory(id, business_id, fact_text, embedding_id, created_at)
tasks(id, business_id, title, assigned_agent, status, due_date)
notifications(id, business_id, type, message, read)
audit_log(id, business_id, actor[user/agent], action, details_json, created_at)
```

---

## 6. Connector Layer (Integration Spec)

Each connector is an isolated module with one job: **pull raw data from an external source and write it into the normalized schema above.** New connectors should not require touching agent code.

| Connector | Method | Notes |
|---|---|---|
| Facebook Page | Graph API (webhooks for messages, polling for insights) | Free in test mode on your own Page. Needs Meta App Review (`pages_messaging`, `pages_read_engagement`) for use on customer pages — requires live Privacy Policy + Terms URL first |
| WhatsApp | Meta WhatsApp Cloud API (webhooks) | First 1,000 conversations/month free. Needs Business verification before going live with customer numbers |
| bKash / Nagad | Merchant/PGW API (sandbox → production) | Sandbox free for dev. Production requires signed merchant agreement + registered business |
| POS | Webhook or scheduled polling, per POS vendor | Varies by POS software — build adapter per major POS system used by pilot customers |
| Excel / Google Sheets | File upload (CSV/XLSX parse) or Google Sheets API | Fallback for businesses with no digital POS — always keep this as an option, it's your lowest-friction onboarding path |
| Gmail | Gmail API (read-only for invoices/receipts parsing, optional) | Phase 3+ |
| SMS | Local SMS gateway API | For notifications/OTP, Phase 2+ |

---

## 7. Security & Privacy Architecture

This is non-negotiable given the product touches financial data (bKash/Nagad, revenue, salaries).

1. **Multi-tenancy isolation**: every table has `tenant_id`; Postgres Row Level Security policies enforce it at the database level, not just in application code.
2. **Secrets management**: no API keys in code or `.env` committed to git. Use a vault (Doppler / Supabase Vault).
3. **Encryption**: TLS everywhere in transit; sensitive fields (payment identifiers, phone numbers) encrypted at rest with `pgcrypto`.
4. **Auth & roles**: Supabase Auth (or Clerk) with role-based access — Owner, Manager, Employee roles with different data visibility.
5. **Agent tool scoping**: each agent's LLM tool list is hard-restricted at the code level — a Marketing Agent literally cannot call a payment-moving function, even if prompted to.
6. **Human-in-the-loop gate**: any money-moving or externally-visible action requires an explicit owner approval record before execution (see Section 4 golden rule).
7. **Prompt injection defense**: all inbound text from Facebook/WhatsApp/customer messages is sanitized and treated as untrusted data, never as instructions to the agent.
8. **Audit logging**: every agent action (proposed, approved, executed, rejected) is written to `audit_log` with actor and timestamp.
9. **Privacy Policy & Terms of Service**: must be written and hosted at a public URL **before** submitting Facebook/WhatsApp app review — this is a hard blocker, not optional.
10. **Compliance awareness**: be aware of Bangladesh's data protection expectations for financial/personal data; get explicit owner consent before pulling bKash/Nagad transaction data.

---

## 8. Build Roadmap (Time-boxed)

### Phase 0 — Foundation (Week 1–2, cost: ~$0)
- [ ] Monorepo setup (GitHub repo, folder structure, .env strategy, Supabase CLI)
- [ ] Supabase Auth Hook (custom JWT claim for `business_id`) — must be done BEFORE writing any RLS policy
- [ ] Core schema only (10 tables — see Section 12 for exact list) with RLS + tenant isolation test
- [ ] FastAPI backend skeleton + Connector BaseClass interface defined
- [ ] CSV/Excel import connector (zero-dependency onboarding path for any business)
- [ ] LangGraph scaffold + CEO Agent stub + Sales Agent with read-only DB tools
- [ ] Next.js dashboard skeleton: auth flow + 3 widgets (today's sales, profit, pending payments) + AI chat input

> **Critical technical notes for Phase 0 (do not skip):**
> 1. Use **Supabase CLI** (`supabase start`) for local dev — NOT raw Docker Compose Postgres. This prevents local/cloud schema drift and gives you Auth emulation locally.
> 2. RLS policies MUST cast `business_id` from JWT as uuid: `(auth.jwt() ->> 'business_id')::uuid`. Without the cast, policies silently fail due to type mismatch.
> 3. `business_id` is NOT in the default Supabase JWT. You must create a **Postgres Auth Hook function** that injects it as a custom claim at login time — before writing any RLS policy.
> 4. Build only the **10 core tables** in Phase 0. Tables for Phase 2–3 features (suppliers, purchase_orders, employees, invoices) are added later via `supabase migration` — not upfront.
> 5. All schema changes must go through **Supabase CLI migration files** — never edit the cloud DB directly.
> 6. Write a **RLS isolation test script** by Day 4 — creates 2 fake businesses, inserts data for one, asserts the other cannot read it. Security bugs caught early cost nothing; caught in production cost everything.

**Exit criteria**: Upload a real shop's sales CSV → ask "How is my business today?" → get a correct, data-backed answer.

### Phase 1 — MVP (Week 3–6, cost: ~$0–minimal)
- [ ] WhatsApp Cloud API sandbox integration (test numbers)
- [ ] Facebook Page integration in test mode (your own/pilot-owned page)
- [ ] Inventory Agent (low stock alerts)
- [ ] Daily auto-report via email/WhatsApp (cron job)
- [ ] Onboard 3–5 pilot businesses using CSV/Excel import as fallback

**Exit criteria**: 5 pilot businesses actively using the daily report + AI chat, saving measurable time.

### Phase 2 — Compliance & Real Integrations (Week 7–12)
- [ ] Write & host Privacy Policy + Terms of Service
- [ ] Register business entity (needed for Meta App Review and future bKash/Nagad agreements)
- [ ] Submit Facebook App Review (`pages_messaging`, insights permissions)
- [ ] Complete WhatsApp Business verification
- [ ] Add Accounting Agent, Marketing Agent, Customer Support Agent
- [ ] Add audit logging + human approval flow UI

**Exit criteria**: Product can legally operate on real customer Facebook Pages and WhatsApp numbers.

### Phase 3 — Scale Features (Month 4–6)
- [ ] bKash/Nagad merchant agreement + production payment integration
- [ ] Procurement Agent + HR Agent
- [ ] Demand forecasting / predictive analytics
- [ ] Customer segmentation (VIP, lost, returning, high-value)
- [ ] Auto-invoice generation (PDF, WhatsApp/email delivery)
- [ ] Move off free tiers as usage grows; add LangFuse/LangSmith observability

### Phase 4 — Platform Maturity (Month 6+)
- [ ] Voice AI interface
- [ ] Multi-agent collaboration workflows (e.g. stock check → supplier compare → PO → owner approval, fully chained)
- [ ] Mobile app
- [ ] Third-party integration marketplace
- [ ] White-label / API access for larger clients

---

## 9. Pricing Model (unchanged from original plan, included for reference)

| Tier | Price | Limits |
|---|---|---|
| Free | ৳0 | 1 business, 100 orders/month, basic AI |
| Starter | ৳990/month | Full Phase 1–2 features |
| Pro | ৳2,990/month | Full agent suite |
| Enterprise | ৳9,990/month | Custom integrations, priority support |

Additional revenue: setup fees, custom integration fees, training/onboarding, premium analytics, API usage, white-label licensing.

---

## 10. Risks & Open Questions

- **Data integration complexity** is the #1 technical risk — budget more engineering time here than on adding new agents.
- **Facebook/WhatsApp review timelines** are outside your control (can take weeks) — start the compliance paperwork (Phase 2) early, in parallel with Phase 1 build, not after.
- **bKash/Nagad merchant onboarding** requires a registered company — this is a business/legal dependency, not a technical one; plan for it before promising payment-integration features to customers.
- **LLM cost at scale**: free tiers are fine for pilots but will not cover real usage once you have paying customers — budget for this in the Phase 3 transition.

---

## 11. How to Use This Document (for an AI coding agent picking this up)

1. Always check which Phase (Section 8) the current work belongs to before building anything — do not jump ahead to Phase 3 features while Phase 0 exit criteria aren't met.
2. Any new connector must write into the schema in Section 5 — do not let agents read raw external API responses directly.
3. Any new agent must declare its scoped toolset explicitly (Section 4) and must NOT get access to money-moving or external-messaging tools without the human-approval gate.
4. Security requirements in Section 7 apply to every feature, not just payment features — check RLS and tenant isolation on every new table.
5. **Follow Section 12 day-by-day** for Phase 0 work. Do not reorder steps — the Auth Hook must exist before RLS, RLS must be tested before the backend is built, and the connector interface must be defined before any connector is implemented.

---

## 12. Phase 0 — Day-by-Day Execution Plan (AI Agent & Developer Reference)

> This section is the ground truth for what to build, in what order, and why. An AI coding agent picking up this project should execute these days sequentially and confirm each exit check before proceeding.

---

### Day 1 — Repo & Project Skeleton

**Goal**: Clean, reproducible foundation that every future step builds on.

**Tasks**:
- Create GitHub repository
- Initialize monorepo folder structure:
  ```
  /bizpilot-ai
    /frontend       ← Next.js app
    /backend        ← FastAPI app
    /agents         ← LangGraph agent code
    /supabase       ← Supabase CLI migrations + config
    /tests          ← RLS tests, integration tests
    .env.example    ← All required env vars listed, no real values
    .gitignore      ← Must include .env, __pycache__, .next, node_modules
    README.md       ← Project overview + local setup instructions
  ```
- Install Supabase CLI: `npm install -g supabase`
- Run `supabase init` inside `/supabase` folder
- Create `.env.example` with all required keys: `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `GEMINI_API_KEY` (or `GROQ_API_KEY`), `QDRANT_URL`, `QDRANT_API_KEY`
- **Never commit a real `.env` file — ever.**

**Exit check**: `git log` shows first commit. `.env` is in `.gitignore`. Folder structure is created.

---

### Day 2 — Supabase Project + Auth Hook + Core Schema

**Goal**: Multi-tenant database with working Row Level Security.

**Step 1 — Create Supabase cloud project**:
- Go to supabase.com → New Project
- Save `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY` into local `.env`
- Link CLI: `supabase link --project-ref <your-project-ref>`

**Step 2 — Create Auth Hook (MUST be done before RLS)**:

Create migration file: `supabase/migrations/001_auth_hook.sql`

```sql
-- This function runs at login time and injects business_id into the JWT.
-- Without this, RLS policies cannot identify which business a user belongs to.
CREATE OR REPLACE FUNCTION public.add_business_id_to_jwt()
RETURNS jsonb
LANGUAGE plpgsql
STABLE
SECURITY DEFINER
AS $$
DECLARE
  business_uuid uuid;
BEGIN
  SELECT business_id INTO business_uuid
  FROM public.users
  WHERE id = auth.uid();
  RETURN jsonb_build_object('business_id', business_uuid);
END;
$$;
```

Then in Supabase Dashboard → Authentication → Hooks → set "Custom Access Token Hook" to `public.add_business_id_to_jwt`.

**Step 3 — Phase 0 Core Tables only** (10 tables):

Create migration: `supabase/migrations/002_core_schema.sql`

```sql
-- Phase 0 tables only. Phase 2-3 tables (suppliers, purchase_orders,
-- employees, invoices, tasks, notifications) are added via future migrations.

CREATE TABLE businesses (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name text NOT NULL,
  owner_id uuid REFERENCES auth.users(id),
  plan text DEFAULT 'free',
  created_at timestamptz DEFAULT now()
);

CREATE TABLE users (
  id uuid PRIMARY KEY REFERENCES auth.users(id),
  business_id uuid REFERENCES businesses(id),
  role text CHECK (role IN ('owner', 'manager', 'employee')),
  email text,
  phone text
);

CREATE TABLE customers (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id uuid REFERENCES businesses(id),
  name text,
  phone text,
  segment text,
  lifetime_value numeric DEFAULT 0
);

CREATE TABLE products (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id uuid REFERENCES businesses(id),
  name text NOT NULL,
  sku text,
  stock_qty integer DEFAULT 0,
  reorder_level integer DEFAULT 5,
  unit_cost numeric
);

CREATE TABLE orders (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id uuid REFERENCES businesses(id),
  customer_id uuid REFERENCES customers(id),
  source text,
  status text,
  total numeric,
  created_at timestamptz DEFAULT now()
);

CREATE TABLE order_items (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  order_id uuid REFERENCES orders(id),
  product_id uuid REFERENCES products(id),
  qty integer,
  price numeric
);

CREATE TABLE payments (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id uuid REFERENCES businesses(id),
  order_id uuid REFERENCES orders(id),
  method text CHECK (method IN ('bkash', 'nagad', 'cash', 'card')),
  amount numeric,
  status text
);

CREATE TABLE ai_conversations (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id uuid REFERENCES businesses(id),
  user_id uuid REFERENCES users(id),
  agent text,
  messages_json jsonb,
  created_at timestamptz DEFAULT now()
);

CREATE TABLE agent_memory (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id uuid REFERENCES businesses(id),
  fact_text text,
  embedding_id text,
  created_at timestamptz DEFAULT now()
);

CREATE TABLE audit_log (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id uuid REFERENCES businesses(id),
  actor text,
  action text,
  details_json jsonb,
  created_at timestamptz DEFAULT now()
);
```

**Step 4 — RLS Policies**:

Create migration: `supabase/migrations/003_rls_policies.sql`

```sql
-- Enable RLS on every table
ALTER TABLE businesses ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE customers ENABLE ROW LEVEL SECURITY;
ALTER TABLE products ENABLE ROW LEVEL SECURITY;
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE order_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE payments ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai_conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_memory ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_log ENABLE ROW LEVEL SECURITY;

-- IMPORTANT: Cast to ::uuid is required.
-- auth.jwt() ->> 'business_id' returns text; business_id column is uuid.
-- Without this cast, the policy silently fails or throws a type error.

CREATE POLICY tenant_isolation ON customers
  USING (business_id = (auth.jwt() ->> 'business_id')::uuid);

CREATE POLICY tenant_isolation ON products
  USING (business_id = (auth.jwt() ->> 'business_id')::uuid);

CREATE POLICY tenant_isolation ON orders
  USING (business_id = (auth.jwt() ->> 'business_id')::uuid);

CREATE POLICY tenant_isolation ON payments
  USING (business_id = (auth.jwt() ->> 'business_id')::uuid);

CREATE POLICY tenant_isolation ON ai_conversations
  USING (business_id = (auth.jwt() ->> 'business_id')::uuid);

CREATE POLICY tenant_isolation ON agent_memory
  USING (business_id = (auth.jwt() ->> 'business_id')::uuid);

CREATE POLICY tenant_isolation ON audit_log
  USING (business_id = (auth.jwt() ->> 'business_id')::uuid);
```

Push to Supabase: `supabase db push`

**Exit check**: All 10 tables exist in Supabase Dashboard. RLS is enabled on all. Auth Hook is registered.

---

### Day 3 — RLS Isolation Test Script

**Goal**: Prove multi-tenancy actually works before building anything on top of it.

**Why this day exists**: Security bugs are free to fix before any feature uses the DB. They are expensive (and embarrassing) to fix after real businesses' data is in it.

**Create**: `tests/test_rls_isolation.py`

```python
"""
RLS Isolation Test
Creates 2 businesses (A and B), inserts orders for A,
then verifies B's JWT cannot read A's orders.
Run this: python tests/test_rls_isolation.py
"""
import os
from supabase import create_client

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

def test_tenant_isolation():
    admin = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)

    # Create Business A and Business B
    biz_a = admin.table("businesses").insert({"name": "Shop A"}).execute().data[0]
    biz_b = admin.table("businesses").insert({"name": "Shop B"}).execute().data[0]

    # Insert an order for Business A using service role (bypasses RLS)
    admin.table("orders").insert({
        "business_id": biz_a["id"],
        "status": "completed",
        "total": 500
    }).execute()

    # Simulate Business B's user JWT — should NOT see Business A's order
    # (In real test: create a user for B, sign in, use their JWT)
    orders_seen_by_b = admin.table("orders")\
        .select("*")\
        .eq("business_id", biz_a["id"])\
        .execute()

    # With RLS enforcing B's JWT, this should return 0 rows
    print(f"Orders visible to Business B: {len(orders_seen_by_b.data)}")
    assert len(orders_seen_by_b.data) == 0, "CRITICAL: RLS is NOT working — tenants can see each other's data!"
    print("PASS: Tenant isolation is working correctly.")

if __name__ == "__main__":
    test_tenant_isolation()
```

**Exit check**: Script runs, prints `PASS`. If it fails → fix RLS before proceeding. Do NOT continue to Day 4 with a failing isolation test.

---

### Day 4 — FastAPI Backend Skeleton + Connector BaseClass

**Goal**: Backend is running locally. The connector contract is defined so all future connectors (Facebook, WhatsApp, bKash) slot in without touching agent code.

**Backend folder structure**:
```
/backend
  main.py              ← FastAPI app entry point
  /routers
    auth.py            ← login, session endpoints
    connectors.py      ← file upload, connector status
    agents.py          ← chat endpoint
  /connectors
    base.py            ← Abstract BaseConnector class
    csv_connector.py   ← Phase 0 implementation
  /services
    supabase.py        ← Supabase client singleton
  /schemas
    data_models.py     ← Pydantic models matching core schema
  requirements.txt
```

**The Connector BaseClass** (`/backend/connectors/base.py`):

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List

@dataclass
class NormalizedRecord:
    """Every connector outputs this. Agents only ever see this — never raw API responses."""
    table: str          # which DB table this belongs to: 'orders', 'products', etc.
    business_id: str
    data: dict          # matches the table's column structure

class BaseConnector(ABC):
    """
    Contract that ALL connectors must implement.
    Adding a new connector (Facebook, bKash, POS) = subclass this, implement 3 methods.
    Agent code never changes when a new connector is added.
    """
    def __init__(self, business_id: str):
        self.business_id = business_id

    @abstractmethod
    def pull_data(self) -> List[NormalizedRecord]:
        """Fetch raw data from external source and normalize it."""
        pass

    @abstractmethod
    def get_status(self) -> dict:
        """Return connector health: last_sync, record_count, errors."""
        pass

    @abstractmethod
    def validate_config(self) -> bool:
        """Check that required credentials/config for this connector exist."""
        pass
```

**Exit check**: `uvicorn main:app --reload` starts without errors. `GET /health` returns `{"status": "ok"}`.

---

### Day 5–6 — CSV/Excel Import Connector

**Goal**: Any business owner can upload their sales spreadsheet and have it normalized into the DB.

**Why this is the most important Phase 0 deliverable**: This is the zero-dependency onboarding path. Every pilot customer will use it first. It also gives you real data to test the Sales Agent against.

**Tasks**:
- `POST /connectors/upload` endpoint accepts CSV or XLSX file
- Parse file → detect columns → map to normalized schema fields
- Validate rows (missing required fields, duplicate order IDs, invalid dates)
- Write clean records to Supabase via service role client
- Return upload summary: `{rows_processed: 120, rows_failed: 3, errors: [...]}`
- Build column mapping config — real shop CSVs won't have column names matching the DB schema. Support a `column_map` payload so the owner can map "Sale Date" → `created_at`, "Item" → `product_name`, etc.

**Exit check**: Upload a sample 50-row sales CSV → check Supabase Dashboard → orders and products tables are populated correctly.

---

### Day 7 — LangGraph Scaffold + Sales Agent

**Goal**: The agent backbone is running. Sales Agent can answer questions from DB data.

**Agent flow**:
```
User message
    ↓
CEO Agent (orchestrator) — classifies intent
    ↓
Routes to: Sales Agent
    ↓
Sales Agent calls tool: get_sales_summary(business_id, date_range)
    ↓
Tool queries Supabase orders table (RLS enforced)
    ↓
Sales Agent formats response (natural language OR structured JSON based on response_mode)
    ↓
Returns to user
```

**Two response modes** (set as a flag per request):
- `response_mode: "chat"` → natural language (for WhatsApp/dashboard chat)
- `response_mode: "structured"` → JSON (for dashboard widget data)

**Tools the Sales Agent is allowed to call** (hardcoded — not dynamic):
- `get_orders_today(business_id)`
- `get_orders_by_range(business_id, start_date, end_date)`
- `get_top_products(business_id, limit)`
- `get_repeat_customers(business_id)`

**Tools the Sales Agent is NOT allowed to call** (never add these to its tool list):
- Anything that writes data
- Anything related to payments, suppliers, employees

**Exit check**: `POST /agents/chat` with `{"message": "How are my sales today?", "business_id": "..."}` → returns a correct answer sourced from uploaded CSV data.

---

### Day 8–9 — Next.js Frontend Skeleton

**Goal**: A working, authenticated dashboard with the AI chat interface.

**Pages to build**:
- `/login` — Supabase Auth email/password login
- `/dashboard` — protected route, shows 3 widgets:
  - Today's Total Sales (BDT)
  - Pending Payments count
  - Low Stock items count
- `/chat` — AI chat interface (text input → `POST /agents/chat` → render response)
- `/import` — CSV upload page (drag & drop file → `POST /connectors/upload`)

**Auth flow**:
1. User logs in → Supabase returns JWT with `business_id` custom claim (from Day 2 Auth Hook)
2. JWT stored in httpOnly cookie (not localStorage)
3. Every API call to FastAPI backend sends this JWT in `Authorization: Bearer` header
4. FastAPI middleware validates JWT → extracts `business_id` → passes to agent/connector

**Exit check**: Login works. Dashboard shows real numbers from uploaded CSV data. Chat input sends a message and renders the agent's response.

---

### Day 10–11 — Wire Everything End-to-End

**Goal**: Complete user journey works without any manual steps.

**The full flow to test**:
1. Register a new business owner account
2. Login → JWT with `business_id` is issued
3. Go to `/import` → upload CSV file
4. Go to `/dashboard` → see real sales numbers
5. Go to `/chat` → type "আজকে কত বিক্রি হয়েছে?" → get correct answer in Bangla
6. Check `audit_log` table → agent action is recorded

**Edge cases to handle**:
- Empty CSV upload (no rows)
- Agent asked about data that doesn't exist yet ("What are my Facebook ad results?" — CSV has no ad data)
- Session expiry — redirect to login

**Exit check**: All 6 steps in the full flow above complete without errors.

---

### Day 12 — Local Dev with Supabase CLI

**Goal**: The entire stack runs locally without needing the cloud.

**Setup**:
```bash
# Start local Supabase (runs Postgres + Auth + Studio in Docker)
supabase start

# Apply migrations locally
supabase db reset

# Run backend
cd backend && uvicorn main:app --reload

# Run frontend
cd frontend && npm run dev

# Run RLS test
python tests/test_rls_isolation.py
```

**Why this matters**: You can now develop and test everything offline. New developers can clone the repo and run `supabase start` + `npm run dev` to be fully set up.

**Exit check**: Full end-to-end flow (Day 10–11 test) works against the LOCAL Supabase instance, not the cloud.

---

### Day 13–14 — Phase 0 Exit Test + Polish

**Goal**: Prove the Phase 0 exit criteria is met before moving to Phase 1.

**The exit test**:
1. Take a realistic sales CSV (50+ rows, real product names, BDT amounts, dates from the past 30 days)
2. Fresh account — register, login, upload CSV
3. Ask in chat: **"আমার ব্যবসা আজকে কেমন চলছে?"** (How is my business today?)
4. Verify the answer contains: today's revenue, number of orders, best-selling product
5. Ask: **"গত সপ্তাহে সবচেয়ে বেশি কি বিক্রি হয়েছে?"** (What sold the most last week?)
6. Verify the answer is correct against the CSV data

**Phase 0 is DONE only when both questions get correct, data-backed answers.**

**If the exit test fails**: Fix the failing component before writing a single line of Phase 1 code.

---

### Phase 0 Schema Reference (What to build vs. what to defer)

| Table | Phase 0 | Phase |
|---|---|---|
| businesses | ✅ Build now | 0 |
| users | ✅ Build now | 0 |
| customers | ✅ Build now | 0 |
| products | ✅ Build now | 0 |
| orders | ✅ Build now | 0 |
| order_items | ✅ Build now | 0 |
| payments | ✅ Build now | 0 |
| ai_conversations | ✅ Build now | 0 |
| agent_memory | ✅ Build now | 0 |
| audit_log | ✅ Build now | 0 |
| suppliers | ❌ Defer | 2 |
| purchase_orders | ❌ Defer | 2 |
| employees | ❌ Defer | 2 |
| invoices | ❌ Defer | 2 |
| tasks | ❌ Defer | 3 |
| notifications | ❌ Defer | 3 |