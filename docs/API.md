# API Documentation

## Authentication Endpoints

### Register
```http
POST /api/auth/register/
Content-Type: application/json

{
  "email": "user@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "password": "SecurePassword123!",
  "password_confirm": "SecurePassword123!"
}

Response: 201 Created
{
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "role": "sales_exec"
  },
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### Login
```http
POST /api/auth/login/
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePassword123!"
}

Response: 200 OK
{
  "user": {...},
  "access": "...",
  "refresh": "..."
}
```

### Refresh Token
```http
POST /api/auth/refresh/
Content-Type: application/json

{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}

Response: 200 OK
{
  "access": "new_access_token"
}
```

### Password Reset Request
```http
POST /api/auth/password-reset/
Content-Type: application/json

{
  "email": "user@example.com"
}

Response: 200 OK
{
  "message": "Password reset email sent"
}
```

---

## Lead Endpoints

### List Leads
```http
GET /api/leads/?status=new&priority=hot&owner=uuid&page=1
Authorization: Bearer {access_token}

Response: 200 OK
{
  "count": 100,
  "next": "...",
  "previous": null,
  "results": [
    {
      "id": "uuid",
      "first_name": "Jane",
      "last_name": "Smith",
      "email": "jane@company.com",
      "company_name": "Tech Corp",
      "status": "new",
      "source": "website",
      "owner": "uuid",
      "owner_name": "John Doe",
      "ai_score": 85,
      "priority": "hot",
      "qualification_status": "qualified",
      "estimated_value": 50000,
      "created_at": "2024-01-20T10:30:00Z"
    }
  ]
}
```

### Get Lead Detail
```http
GET /api/leads/{id}/
Authorization: Bearer {access_token}

Response: 200 OK
{
  "id": "uuid",
  "first_name": "Jane",
  "last_name": "Smith",
  ... (all fields),
  "notes": [
    {
      "id": "uuid",
      "content": "Called Jane, interested in demo",
      "user_name": "John Doe",
      "created_at": "2024-01-20T11:00:00Z"
    }
  ],
  "activities": [...],
  "tasks": [...]
}
```

### Create Lead
```http
POST /api/leads/
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "first_name": "Jane",
  "last_name": "Smith",
  "email": "jane@company.com",
  "phone": "+1234567890",
  "company_name": "Tech Corp",
  "industry": "Technology",
  "title": "VP Sales",
  "source": "website",
  "estimated_value": 50000,
  "owner": "uuid"
}

Response: 201 Created
```

### Update Lead
```http
PUT /api/leads/{id}/
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "status": "qualified",
  "priority": "hot"
}

Response: 200 OK
```

### Score Lead (AI)
```http
POST /api/leads/{id}/score_lead/
Authorization: Bearer {access_token}

Response: 200 OK
{
  "score": 85,
  "priority": "hot",
  "reasoning": "High engagement from VP-level contact at technology company with significant estimated deal value.",
  "suggested_action": "Schedule demo call within 48 hours"
}
```

### Qualify Lead (AI)
```http
POST /api/leads/{id}/qualify_lead/
Authorization: Bearer {access_token}

Response: 200 OK
{
  "is_qualified": true,
  "confidence": 92,
  "reasoning": "Meets all qualification criteria: 500+ employees, SaaS industry, VP decision-maker",
  "suggested_action": "Move to Sales Manager for assignment"
}
```

### Find Duplicate Leads
```http
GET /api/leads/{id}/duplicates/
Authorization: Bearer {access_token}

Response: 200 OK
{
  "duplicates": [
    {
      "lead_id": "uuid",
      "similarity_score": 95,
      "reason": "Same email address"
    },
    {
      "lead_id": "uuid",
      "similarity_score": 78,
      "reason": "Similar company & details"
    }
  ]
}
```

### Convert to Customer
```http
POST /api/leads/{id}/convert_to_customer/
Authorization: Bearer {access_token}

Response: 200 OK
{
  "id": "uuid",
  "status": "won",
  "converted_to_customer_at": "2024-01-20T12:00:00Z",
  "customer": {
    "id": "uuid",
    "name": "Tech Corp",
    "industry": "Technology"
  }
}
```

---

## Deal Endpoints

### List Deals
```http
GET /api/deals/?stage=uuid&owner=uuid&is_won=false
Authorization: Bearer {access_token}

Response: 200 OK
{
  "count": 50,
  "results": [
    {
      "id": "uuid",
      "title": "Enterprise CRM Implementation",
      "customer": "uuid",
      "customer_name": "Tech Corp",
      "value": 100000,
      "probability": 75,
      "stage": "uuid",
      "stage_name": "Proposal",
      "expected_close_date": "2024-02-28",
      "owner": "uuid",
      "risk_score": 35,
      "risk_level": "low",
      "forecast_value": 75000,
      "created_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

### Get Deal
```http
GET /api/deals/{id}/
Authorization: Bearer {access_token}
```

### Create Deal
```http
POST /api/deals/
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "customer": "uuid",
  "title": "Enterprise CRM Implementation",
  "description": "Full CRM platform for 500+ users",
  "stage": "uuid",
  "value": 100000,
  "probability": 50,
  "expected_close_date": "2024-03-31",
  "owner": "uuid"
}

Response: 201 Created
```

### Assess Deal Risk (AI)
```http
POST /api/deals/{id}/assess_risk/
Authorization: Bearer {access_token}

Response: 200 OK
{
  "risk_score": 45,
  "risk_level": "medium",
  "alerts": [
    "No activity for 10 days",
    "Close date within 30 days"
  ],
  "recovery_suggestions": [
    "Schedule executive call to understand blockers",
    "Send updated proposal with ROI analysis",
    "Offer accelerated onboarding timeline"
  ]
}
```

### Kanban Pipeline View
```http
GET /api/deals/pipeline/
Authorization: Bearer {access_token}

Response: 200 OK
{
  "Prospecting": [...deals],
  "Qualified": [...deals],
  "Proposal": [...deals],
  "Negotiation": [...deals],
  "Closed Won": [...deals]
}
```

### Get Revenue Forecast
```http
GET /api/deals/forecast/
Authorization: Bearer {access_token}

Response: 200 OK
{
  "total_forecast_value": 500000,
  "forecast_by_date": {
    "2024-02-28": 150000,
    "2024-03-31": 200000,
    "2024-04-30": 150000
  },
  "pipeline_health_score": 78,
  "stage_distribution": {
    "Prospecting": 5,
    "Proposal": 3,
    "Negotiation": 2
  },
  "open_deal_count": 10,
  "average_deal_value": 50000
}
```

---

## Task Endpoints

### List Tasks
```http
GET /api/tasks/?status=open&assigned_to=uuid&due_date__gte=2024-01-20
Authorization: Bearer {access_token}
```

### Create Task
```http
POST /api/tasks/
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "title": "Follow up with Jane Smith",
  "description": "Call to discuss proposal feedback",
  "assigned_to": "uuid",
  "priority": "high",
  "due_date": "2024-01-22T14:00:00Z",
  "lead": "uuid"
}

Response: 201 Created
```

### Mark Task Completed
```http
POST /api/tasks/{id}/mark_completed/
Authorization: Bearer {access_token}

Response: 200 OK
{
  "id": "uuid",
  "status": "completed",
  "completed_at": "2024-01-20T15:30:00Z"
}
```

---

## Activity Endpoints

### Log Activity
```http
POST /api/activities/
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "activity_type": "call",
  "title": "Initial Discovery Call",
  "content": "Discussed current pain points and budget. Client very interested.",
  "duration_minutes": 30,
  "attendees": ["Jane Smith", "John Doe"],
  "lead": "uuid"
}

Response: 201 Created
{
  "id": "uuid",
  "activity_type": "call",
  "title": "Initial Discovery Call",
  "ai_summary": "Jane Smith from Tech Corp discussed their CRM challenges. Key pain points: lack of sales visibility and lead scoring. Budget allocated: $50K-$100K. Expressed strong interest.",
  "ai_action_items": [
    "Send product demo link",
    "Schedule 2nd meeting with IT director",
    "Prepare ROI calculator for their company size"
  ],
  "next_steps": "Schedule follow-up meeting within 48 hours"
}
```

---

## AI Assistant Endpoint

### Chat
```http
POST /api/ai-assistant/chat/
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "message": "How many hot leads do I have?"
}

Response: 200 OK
{
  "response": "You have 7 hot leads that need immediate attention. Would you like me to show you details?"
}
```

Example queries:
- "Show me deals at risk"
- "What's my pipeline health?"
- "Summarize my activity this week"
- "Which deals are closing this month?"
- "List all qualified leads"

---

## Common Query Parameters

### Filtering
```
?status=new
?owner=uuid
?priority=hot
?created_at__gte=2024-01-01
?created_at__lte=2024-01-31
```

### Searching
```
?search=jane
?search=tech%20corp
```

### Ordering
```
?ordering=-created_at
?ordering=expected_close_date
```

### Pagination
```
?page=1
?page_size=50
```

---

## Error Responses

### 400 Bad Request
```json
{
  "error": "Validation error",
  "details": {
    "email": ["This field is required"],
    "password": ["Ensure this field has at least 8 characters"]
  }
}
```

### 401 Unauthorized
```json
{
  "detail": "Invalid token"
}
```

### 403 Forbidden
```json
{
  "detail": "You do not have permission to perform this action"
}
```

### 404 Not Found
```json
{
  "detail": "Not found"
}
```

### 429 Too Many Requests (Rate Limiting)
```json
{
  "detail": "Request was throttled. Expected available in 60 seconds."
}
```

### 500 Internal Server Error
```json
{
  "error": "An unexpected error occurred"
}
```

---

## Rate Limiting

- **Standard**: 1000 requests per hour
- **Authenticated**: 5000 requests per hour
- **AI Endpoints**: Based on subscription (10,000-100,000 tokens/month)

---

## Pagination

Default page size: 20 items
Maximum page size: 100 items

Response format:
```json
{
  "count": 100,
  "next": "http://api.example.com/leads/?page=2",
  "previous": null,
  "results": [...]
}
```

---

## Webhooks (Future Feature)

Register webhooks to receive real-time events:
```http
POST /api/webhooks/
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "url": "https://your-app.com/webhooks/crm",
  "events": ["lead.created", "lead.scored", "deal.won"]
}
```

Events:
- `lead.created`
- `lead.updated`
- `lead.scored`
- `lead.qualified`
- `deal.created`
- `deal.updated`
- `deal.won`
- `deal.lost`
- `task.created`
- `task.completed`
