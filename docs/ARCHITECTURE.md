# System Architecture & Design

## 1. High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     CLIENT LAYER (Browser)                      │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │    Next.js Frontend (React + Tailwind CSS + Queries)     │   │
│  │  - Dashboard  - Leads  - Deals  - AI Chat  - Reports     │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
                    ┌─────────┴─────────┐
                    ▼                   ▼
        ┌───────────────────┐  ┌──────────────────┐
        │   REST API        │  │  WebSocket       │
        │   (HTTPS)         │  │  (Real-time)     │
        └────────┬──────────┘  └────────┬─────────┘
                 │                      │
┌────────────────┴──────────────────────┴──────────────────────────┐
│                    BACKEND LAYER (Django)                        │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Django REST Framework (DRF) + Middleware             │    │
│  │  - Authentication (JWT)  - RBAC  - Rate Limiting      │    │
│  │  - Validation  - CORS  - Audit Trails                 │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                   │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐        │
│  │  Auth    │  │   CRM    │  │   AI     │  │ Integr.  │        │
│  │  Module  │  │  Module  │  │  Service │  │  Module  │        │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘        │
│                                                                   │
│  ┌──────────────────────────────────────────────────────┐       │
│  │  Celery (Background Jobs)                            │       │
│  │  - Lead Scoring  - Reminders  - Email  - Reports    │       │
│  └──────────────────────────────────────────────────────┘       │
└────────────────┬──────────────────────────────────────────────────┘
                 │
        ┌────────┴────────┬──────────────┬──────────────┐
        ▼                 ▼              ▼              ▼
    ┌────────┐      ┌──────────┐  ┌──────────┐  ┌──────────┐
    │Supabase│      │ Redis    │  │ OpenAI   │  │RazorPay  │
    │(PostgreSQL)   │(Cache)   │  │ API      │  │ API      │
    └────────┘      └──────────┘  └──────────┘  └──────────┘
```

## 2. Data Flow Architecture

### Lead Capture & Scoring Flow
```
Lead Submission (API/Form)
    │
    ▼
Backend: Create Lead Record
    │
    ├─ Store in PostgreSQL
    └─ Trigger Async Job
            │
            ▼
    Celery Task: AI Scoring
            │
            ├─ Extract Lead Features
            ├─ Call OpenAI GPT-4
            ├─ Calculate Score (0-100)
            ├─ Classify Priority (Hot/Warm/Cold)
            └─ Check for Duplicates
            │
            ▼
    Update Lead Record
            │
            ▼
    Frontend: Real-time Update (WebSocket)
            │
            ▼
    Sales Team Notified
```

### Deal Pipeline Flow
```
Sales Exec: Create/Update Deal
    │
    ▼
Backend: Save Deal + Activity
    │
    ├─ Store Deal Details
    ├─ Log Activity
    └─ Trigger Risk Assessment (if updated)
            │
            ▼
    Celery Task: Risk Analysis
            │
            ├─ Check Inactivity
            ├─ Analyze Deal Signals
            ├─ Generate Risk Score
            └─ Suggest Recovery Actions
            │
            ▼
    Manager Dashboard: Real-time Alert
```

## 3. Database Relationships Diagram

```
┌──────────────┐
│    User      │◄──────┐
├──────────────┤       │ (created_by, assigned_to)
│ id (PK)      │       │
│ email        │       │
│ role         │       │
│ company_id   │───────┼───────┐
└──────────────┘       │       │
        │              │       ▼
        │              │  ┌──────────────┐
        │              │  │   Company    │
        │              │  ├──────────────┤
        │              └──│ id (PK)      │
        │                 │ name         │
        └─────────────────│ owner_id (FK)│
                          │ industry     │
                          └──────────────┘
                                │
        ┌───────────┬───────────┴─────────┬───────────┐
        │           │                     │           │
        ▼           ▼                     ▼           ▼
    ┌─────────┐ ┌─────────┐         ┌──────────┐ ┌────────────┐
    │   Lead  │ │ Contact │         │  Deal    │ │ Customer   │
    ├─────────┤ ├─────────┤         ├──────────┤ ├────────────┤
    │ id (PK) │ │ id (PK) │         │ id (PK)  │ │ id (PK)    │
    │ status  │ │ customer├─────────│ customer │ │ name       │
    │ score   │ │ _id(FK) │         │_id (FK)  │ │ website    │
    │ source  │ │ email   │         │ owner_id │ │ owner_id   │
    │ owner_id│ │ phone   │         │ value    │ │ industry   │
    └─────────┘ └─────────┘         │ stage    │ └────────────┘
        │                           │ prob     │        │
        │                           │ close_dt │        │
        │                           └──────────┘        │
        │                                   │           │
        ▼                                   ▼           ▼
    ┌──────────┐                    ┌───────────┐  ┌──────────────┐
    │  Activity│                    │   Task    │  │   Contact    │
    ├──────────┤                    ├───────────┤  ├──────────────┤
    │ id (PK)  │                    │ id (PK)   │  │ id (PK)      │
    │ type     │                    │ assigned_ │  │ customer_id  │
    │ content  │                    │ to        │  │ designation  │
    │ lead_id  │                    │ due_date  │  │ is_primary   │
    └──────────┘                    │ priority  │  └──────────────┘
                                    │ status    │
                                    └───────────┘

┌───────────────────────────────────────────────────────┐
│           All Entities have:                          │
│  - created_at, updated_at (Timestamps)               │
│  - created_by (User FK)                              │
│  - Notes (One-to-Many)                               │
│  - Attachments (One-to-Many)                         │
│  - AI Logs (One-to-Many) for audit                   │
└───────────────────────────────────────────────────────┘
```

## 4. Authentication & Authorization Flow

```
User Input (Email + Password)
    │
    ▼
POST /api/auth/login
    │
    ▼
Backend Validation
    ├─ Check user exists
    ├─ Verify password (bcrypt)
    └─ Check user is active
            │
            ▼
        Generate Tokens
        ├─ Access Token (15 min)
        ├─ Refresh Token (7 days)
        └─ Store in HTTP-only cookies
            │
            ▼
        Return to Frontend
            │
            ▼
Frontend Storage
    ├─ Access Token → Memory
    ├─ Refresh Token → HTTP-only Cookie
    └─ User Data → Context/Store
            │
            ▼
Subsequent API Requests
    ├─ Include Authorization: Bearer {token}
    └─ Middleware Validation
            │
            ├─ Valid → Proceed
            ├─ Expired → Auto-refresh
            └─ Invalid → Redirect to login
            │
            ▼
Role-Based Access Control (RBAC)
    ├─ Admin: Full access
    ├─ Manager: Team oversight
    └─ Sales Exec: Assigned records only
```

## 5. AI Integration Architecture

```
┌────────────────────────────────────────────────┐
│         AI Feature Trigger Point               │
│  (Lead Created/Updated, Deal State Change...)  │
└────────────────┬───────────────────────────────┘
                 │
    ┌────────────┴──────────────┐
    │                           │
    ▼                           ▼
┌──────────────┐         ┌──────────────┐
│  Async Task  │         │ User Request │
│ (Celery)     │         │ (API Call)   │
└──────────────┘         └──────────────┘
    │                           │
    └───────────┬───────────────┘
                │
                ▼
    ┌─────────────────────────────┐
    │  Feature Service Layer      │
    │ - Prepare prompt & context  │
    │ - Rate limiting check       │
    │ - Cache lookup              │
    └──────────────┬──────────────┘
                   │
    ┌──────────────┴──────────────┐
    │ Cache Hit                   │ Cache Miss
    │                             │
    ▼                             ▼
Return Cached        ┌──────────────────────┐
Result               │ OpenAI API Call      │
                     │ (GPT-4 Turbo)        │
                     │ with structured      │
                     │ prompt & JSON schema │
                     └──────┬───────────────┘
                            │
                            ▼
                   ┌────────────────────┐
                   │ Parse & Validate   │
                   │ Response           │
                   └──────┬─────────────┘
                          │
                          ▼
                   ┌────────────────────┐
                   │ Store in Database  │
                   │ + Cache (Redis)    │
                   └──────┬─────────────┘
                          │
                          ▼
                   ┌────────────────────┐
                   │ Log to AI Audit    │
                   │ Trail              │
                   └──────┬─────────────┘
                          │
                          ▼
                   Return to Caller
```

## 6. Multi-Tenancy & Security Architecture

```
┌──────────────────────────────────────────────────────┐
│          Incoming Request (with JWT)                 │
└────────────────────┬─────────────────────────────────┘
                     │
                     ▼
            ┌─────────────────────┐
            │ Extract User Token  │
            │ Get company_id      │
            └────────┬────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
        ▼                         ▼
    Backend Query         RLS Policy Check
    (company_id filter)   (Database Level)
        │                         │
        └────────────┬────────────┘
                     │
        Only data for user's company
        is accessible
        │
        ▼
    Role-Based Check
    (Admin/Manager/Sales)
        │
        ├─ Admin: All company data
        ├─ Manager: Team data + own
        └─ Sales Exec: Own records
```

## 7. Real-Time Updates Architecture

```
Frontend (WebSocket Client)
    │
    ▼
┌────────────────────────────────┐
│ Django Channels / Daphne       │
│ (WebSocket Handler)            │
└────────┬───────────────────────┘
         │
Backend Event (Lead Updated, etc.)
         │
         ▼
┌────────────────────────────────┐
│ Signal Dispatcher              │
│ - Identify affected users      │
│ - Check permissions (RLS)      │
│ - Format update message        │
└────────┬───────────────────────┘
         │
    ┌────┴────┐
    ▼         ▼
Users with Access
Receive Real-time Update
(LED scored 85, Deal moved to Proposal)
```

## 8. Deployment Architecture

```
┌─────────────────────────────────────────────────────────┐
│          Production Deployment                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Frontend (Vercel)                                     │
│  - Next.js auto-deployment from GitHub                │
│  - CDN & edge functions                               │
│  - Environment secrets management                     │
│                                                         │
│  Backend (AWS ECS / Heroku)                           │
│  - Docker container orchestration                      │
│  - Auto-scaling based on load                          │
│  - Health checks & load balancing                      │
│                                                         │
│  Database (Supabase)                                  │
│  - Managed PostgreSQL                                 │
│  - Automated backups                                  │
│  - Row-Level Security enabled                         │
│                                                         │
│  Cache (Redis Cloud / ElastiCache)                   │
│  - Session store                                      │
│  - AI response cache                                  │
│  - Celery broker                                      │
│                                                         │
│  Background Jobs (Celery Workers)                    │
│  - Separate worker containers                         │
│  - Queue monitoring                                   │
│  - Scheduled tasks (Celery Beat)                     │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

## 9. Data Security & Encryption

```
Data Classification:
├─ Public: Company name, lead source
├─ Internal: Communication history
├─ Confidential: Deal value, pricing
└─ PII: Email, phone, personal data

Encryption Strategy:
├─ In Transit: HTTPS/TLS 1.3
├─ At Rest: Database encryption (Supabase)
├─ Sensitive Fields: Field-level encryption
│  (using cryptography.io)
│  - PII fields encrypted with company key
│  - Searchable via encrypted indices
├─ Audit Trail: Immutable logs
│  - All actions logged
│  - Cannot be modified
│  - Encrypted for PII
└─ Key Management:
   - Rotate API keys quarterly
   - Use environment secrets
   - Never commit keys to repo
```

## 10. Scalability Considerations

### Vertical Scaling
- Increase server resources (CPU, RAM)
- Database optimization (indexes, caching)

### Horizontal Scaling
- Load balancer for backend servers
- Read replicas for database reads
- Separate Celery workers
- CDN for static assets
- ElastiCache for distributed caching

### Database Optimization
- Indexing on frequently queried columns
- Connection pooling (pgBouncer)
- Partitioning for large tables
- Query optimization & EXPLAIN plans

### Caching Strategy
- Redis for: sessions, API responses, AI results
- Client-side: React Query caching
- CDN: Static assets, images
- Invalidation: TTL + event-based

---

This architecture ensures scalability, security, and maintainability while supporting all 19 feature categories.
