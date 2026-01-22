# AI Features & Prompts

## 1. Lead Scoring

### Purpose
Automatically score leads on a 0-100 scale based on firmographics, behavior, and engagement signals.

### Input
```json
{
  "name": "Jane Smith",
  "email": "jane@techcorp.com",
  "company": "Tech Corp",
  "industry": "Technology",
  "title": "VP Sales",
  "estimated_value": 75000,
  "source": "paid_ads",
  "engagement_score": 8.5
}
```

### AI Prompt
```
Analyze and score this B2B lead on a scale of 0-100 for SaaS CRM product fit.

Lead Profile:
- Contact: Jane Smith (VP Sales) at Tech Corp
- Industry: Technology (high-fit)
- Email engagement: Strong interest signals
- Estimated budget: $75K
- Lead source: Paid ads (qualified source)

Scoring Criteria:
1. Company size & industry fit: 30 points
2. Contact seniority/role: 25 points
3. Lead source quality: 20 points
4. Estimated budget: 15 points
5. Engagement signals: 10 points

Respond in JSON format:
{
  "score": <0-100>,
  "priority": "hot|warm|cold",
  "reasoning": "<brief explanation>",
  "suggested_action": "<next step>"
}
```

### Output
```json
{
  "score": 87,
  "priority": "hot",
  "reasoning": "VP-level decision maker at mid-market tech company with strong budget allocated. Came through paid ads (qualified source). High alignment with our ICP.",
  "suggested_action": "Assign to senior AE, schedule product demo within 24 hours"
}
```

### Automation
- Triggered on lead creation/update
- Re-scored weekly or on significant engagement changes
- Cached for 24 hours

---

## 2. Lead Qualification

### Purpose
Determine if a lead meets our Ideal Customer Profile (ICP).

### Qualification Criteria
```
1. Company Size: 50-5000 employees
2. Industry: SaaS, Technology, Finance, Healthcare
3. Decision Maker: VP-level or above in Sales/Revenue
4. Budget: $25K+ annual
5. Use Case: Need for sales acceleration/pipeline management
```

### AI Prompt
```
Analyze this lead against our B2B SaaS CRM ICP.

Lead Details:
- Name: Jane Smith
- Title: VP Sales
- Company: Tech Corp (400 employees)
- Industry: Technology
- Pain Points: Limited sales visibility, manual CRM processes
- Estimated Budget: $50-75K

Our ICP:
- Mid-market SaaS companies (50-5000 employees)
- Technology, Finance, Healthcare industries
- Sales/Revenue leadership roles
- Budget: $25K+ annually
- Need for sales process optimization

Qualification Decision:
{
  "is_qualified": true|false,
  "confidence": <0-100>,
  "reasoning": "<explanation>",
  "suggested_action": "<recommendation>",
  "missing_criteria": ["<criteria>"]
}
```

### Output
```json
{
  "is_qualified": true,
  "confidence": 95,
  "reasoning": "Perfect ICP match - VP Sales at 400-person tech company with clear pain points and allocated budget",
  "suggested_action": "Fast-track to Sales Manager for team assignment",
  "missing_criteria": []
}
```

---

## 3. Duplicate Lead Detection

### Purpose
Identify and prevent duplicate lead entries in the system.

### Matching Criteria
1. Exact email match (100% certainty)
2. Same company + similar name (90%+ confidence)
3. Same company domain + title (70%+ confidence)

### Algorithm
```python
def calculate_similarity(lead1, lead2):
    score = 0
    
    # Email exact match
    if lead1.email and lead2.email:
        if lead1.email == lead2.email:
            return 0.99
    
    # Company name fuzzy match
    if lead1.company and lead2.company:
        similarity = fuzzy_match(lead1.company, lead2.company)
        score += similarity * 0.4
    
    # Email domain match
    if '@' in lead1.email and '@' in lead2.email:
        domain1 = lead1.email.split('@')[1]
        domain2 = lead2.email.split('@')[1]
        if domain1 == domain2:
            score += 0.3
    
    # Name similarity
    if lead1.name and lead2.name:
        name_sim = fuzzy_match(lead1.name, lead2.name)
        score += name_sim * 0.3
    
    return min(score, 1.0)
```

### Output
```json
{
  "duplicates": [
    {
      "lead_id": "uuid-123",
      "similarity_score": 99,
      "reason": "Same email address"
    },
    {
      "lead_id": "uuid-456",
      "similarity_score": 82,
      "reason": "Same company domain + similar name"
    }
  ]
}
```

---

## 4. Deal Risk Assessment

### Purpose
Identify deals at risk of being lost or stalled.

### Risk Factors
```
1. Inactivity: >14 days without activity
2. Timeline: Close date within 7 days, probability <50%
3. Engagement: Zero follow-ups from sales team
4. Stage Duration: Deal in same stage >30 days
5. Probability Mismatch: Probability doesn't match stage norm
```

### AI Prompt
```
Assess risk for this B2B sales deal.

Deal Profile:
- Title: Enterprise CRM Implementation
- Customer: Tech Corp
- Value: $100K
- Stage: Proposal
- Probability: 40%
- Days in stage: 25
- Last activity: 12 days ago
- Expected close: Feb 28, 2024
- Follow-ups completed: 1 of 3 planned

Risk Analysis Criteria:
1. Activity level (last 30 days)
2. Stage progression timeline
3. Probability vs typical stage range
4. Customer engagement signals
5. Team follow-up execution

Response:
{
  "risk_score": <0-100>,
  "risk_level": "low|medium|high",
  "alerts": ["<alert1>", "<alert2>"],
  "recovery_suggestions": ["<action1>", "<action2>"],
  "confidence": <0-100>
}
```

### Output
```json
{
  "risk_score": 62,
  "risk_level": "medium",
  "alerts": [
    "No activity for 12 days - deal appears stalled",
    "Close date in 39 days but still in Proposal stage",
    "Probability (40%) below typical for Proposal stage (60%)"
  ],
  "recovery_suggestions": [
    "Executive call with decision-maker to unblock",
    "Send updated proposal with ROI analysis specific to their company",
    "Offer accelerated implementation timeline",
    "Schedule technical deep-dive with their IT team"
  ],
  "confidence": 87
}
```

---

## 5. Email Generation

### Purpose
Generate personalized, professional sales emails using AI.

### Types
- **Cold Outreach**: Initial contact to new prospects
- **Follow-up**: Re-engage after previous interaction
- **Proposal**: Present solution and pricing
- **Re-engagement**: Win-back for inactive leads

### Cold Outreach Prompt
```
Write a compelling B2B cold outreach email for:
- Recipient: Jane Smith, VP Sales
- Company: Tech Corp (400 people, Technology)
- Product: AI-powered CRM for sales teams
- Goal: Book 30-min discovery call
- Tone: Professional, value-first, brief

Email Guidelines:
1. Personalization (name, company, role)
2. Problem statement (address their pain)
3. Social proof or credibility
4. Specific value prop
5. Soft CTA (meeting, not sale)
6. Length: <150 words

Response JSON:
{
  "subject": "<compelling subject line>",
  "body": "<email body>"
}
```

### Email Output
```json
{
  "subject": "Jane - How Tech Corp could reduce sales cycle by 40%",
  "body": "Hi Jane,\n\nI noticed Tech Corp is scaling aggressively. Most VP Sales we work with struggle with:\n- Lead prioritization at scale\n- Accurate revenue forecasting\n- Sales team alignment\n\nOur AI CRM helps teams like Acme Corp close 40% faster by automating lead qualification and providing real-time pipeline visibility.\n\nWould you be open to a brief 20-min call next week to see if it could help your team?\n\nBest,\nJohn"
}
```

### Template Types

#### Follow-Up Email
```
Subject: Re: {previous_subject}
Body:
Hi {first_name},

Following up on our conversation about {topic}.

[Value-add: share relevant article, case study, or insight]

Are you available {suggested_time} for a quick call?

Best regards
```

#### Proposal Email
```
Subject: Proposal: {company_name} CRM Implementation
Body:
Hi {first_name},

Based on our discussions, I've prepared a tailored proposal for Tech Corp.

Key outcomes:
• 50% reduction in sales cycle
• $XXX annual revenue impact
• 3-month implementation

The attached proposal outlines implementation timeline and investment.

Happy to discuss any questions.
```

#### Re-engagement Email
```
Subject: Check-in: {deal_title}
Body:
Hi {first_name},

It's been a few months since we last spoke. I wanted to check in to see if the timing is better now.

Here's what's new with our product:
[Latest features relevant to their use case]

Would love to reconnect - are you free for 15 mins this week?
```

---

## 6. Activity Summarization

### Purpose
Auto-summarize calls and meetings, extract action items, and suggest next steps.

### Input
```
Activity Type: Call
Duration: 35 minutes
Attendees: Jane Smith (Client), John Doe (Sales Rep)
Notes: "Discussed their current CRM challenges - they use Salesforce but unhappy with complexity. No AI features. Budget of 50-75K allocated. Decision timeline: 60 days. They want native Slack integration. Will send proposals from 3 vendors. Jane will loop in IT director next week. Very positive, 8/10 engagement."
```

### AI Prompt
```
Summarize this sales call and extract action items.

Call Details:
{call_transcript_or_notes}

Analysis Tasks:
1. 2-3 sentence executive summary
2. Extract action items for our team
3. Extract action items for prospect
4. Sentiment analysis
5. Next recommended steps

Response JSON:
{
  "summary": "<concise summary>",
  "our_action_items": ["<item1>", "<item2>"],
  "prospect_action_items": ["<item1>"],
  "sentiment": "positive|neutral|negative",
  "next_steps": "<recommendation>",
  "decision_timeline": "<when>",
  "risk_factors": ["<factor>"]
}
```

### Output
```json
{
  "summary": "Jane discussed their Salesforce dissatisfaction due to complexity and lack of AI. Strong interest in our solution. $50-75K budget approved, 60-day decision window. Requires native Slack integration.",
  "our_action_items": [
    "Send product demo tailored to Salesforce migration",
    "Prepare ROI calculator comparing to Salesforce",
    "Build demo with Slack integration highlights",
    "Gather case study of similar Salesforce migration"
  ],
  "prospect_action_items": [
    "Loop in IT director for technical requirements",
    "Review proposals from 3 vendors",
    "Clarify integration priorities"
  ],
  "sentiment": "positive",
  "next_steps": "Schedule technical demo with IT director within 5 days",
  "decision_timeline": "60 days",
  "risk_factors": ["Vendor comparison process - high switching pressure"]
}
```

---

## 7. Revenue Forecasting

### Purpose
Predict monthly revenue and pipeline health based on deal stages and probabilities.

### Calculation
```
Forecast Value = Σ(Deal Value × Probability % × Stage Multiplier)

Stage Multipliers:
- Prospecting: 0.1 (10% weight)
- Qualified: 0.3 (30% weight)
- Proposal: 0.6 (60% weight)
- Negotiation: 0.9 (90% weight)
- Closed Won: 1.0 (100%)
```

### Pipeline Health Score (0-100)
```
Factors:
1. Deal age distribution (-5 points per 30 days stalled)
2. Probability accuracy vs stage (-2 points per variance)
3. Activity frequency (+3 points per activity in last 7 days)
4. Win rate trend (+5 points if improving, -5 if declining)
5. Forecast predictability (+10 if on track)

Score = 100 - (age_penalty + variance_penalty - activity_bonus + trend_bonus + predictability_bonus)
```

### Output
```json
{
  "total_forecast_value": 500000,
  "forecast_by_date": {
    "2024-02-28": 150000,
    "2024-03-31": 200000,
    "2024-04-30": 150000
  },
  "pipeline_health_score": 78,
  "deal_count_by_stage": {
    "Prospecting": 5,
    "Qualified": 3,
    "Proposal": 4,
    "Negotiation": 2
  },
  "average_deal_value": 50000,
  "weighted_average_probability": 62,
  "insights": [
    "March should be strong month - $200K pipeline",
    "2 deals at risk of slipping to April",
    "Sales team on track to hit quota"
  ]
}
```

---

## 8. Natural Language CRM Queries

### Purpose
Allow users to ask questions about their CRM data in natural language.

### Supported Query Types

#### Lead Queries
```
"How many hot leads do I have?"
"Show me all qualified leads from last week"
"Which leads are my highest value?"
"Leads that haven't been contacted in 30 days"
"Leads by source and status"
```

#### Deal Queries
```
"What's our pipeline health?"
"Which deals are at risk?"
"Revenue forecast for next quarter?"
"Deals closing this month?"
"Average deal value by stage"
```

#### Task/Activity Queries
```
"What's my task list for this week?"
"Show overdue tasks"
"My activity summary for today"
"Time spent on each customer"
```

### Implementation
```python
def process_natural_language_query(message: str, company_id: str):
    # 1. Classify intent
    intent = classify_intent(message)  # leads, deals, tasks, etc.
    
    # 2. Extract entities
    entities = extract_entities(message)  # date ranges, names, etc.
    
    # 3. Build SQL query
    query = build_query(intent, entities)
    
    # 4. Execute and format
    results = execute_query(query)
    response = format_results(results, intent)
    
    return response
```

---

## Token Management

### Token Usage by Feature
- **Lead Scoring**: ~150 tokens
- **Lead Qualification**: ~100 tokens
- **Duplicate Detection**: ~80 tokens
- **Deal Risk Assessment**: ~200 tokens
- **Email Generation**: ~300 tokens
- **Activity Summarization**: ~400 tokens
- **Revenue Forecasting**: ~150 tokens
- **NL Queries**: ~100-200 tokens

### Monthly Token Allocations
- **Free Plan**: 10,000 tokens
- **Starter**: 50,000 tokens
- **Professional**: 200,000 tokens
- **Enterprise**: Unlimited

### Caching Strategy
- Lead scores: Cache 24 hours
- Forecasts: Cache 6 hours
- Email drafts: Don't cache (always fresh)
- Activity summaries: Cache 7 days
- NL queries: Cache 1 hour

---

## Error Handling

### OpenAI API Errors
```
{
  "error": "rate_limit_exceeded",
  "message": "Too many requests",
  "retry_after": 60
}
```

Response: Show cached result or fallback to basic scoring

### Token Exhaustion
```
{
  "error": "token_quota_exceeded",
  "remaining_tokens": 0,
  "upgrade_required": true
}
```

Response: Show upgrade prompt to user

### Invalid Input
```
{
  "error": "invalid_lead_data",
  "message": "Email is required for scoring"
}
```

Response: Return 400 with validation error

---

## Quality Assurance

### Validation Checks
- ✓ Score range: 0-100
- ✓ Priority values: hot/warm/cold
- ✓ Risk levels: low/medium/high
- ✓ Email body: <2000 characters
- ✓ Actionable recommendations provided
- ✓ Reasoning is explainable

### Testing
```python
# Test lead scoring accuracy
test_leads = [
    {"name": "VP at 1000-person tech company", "expected_score": 85},
    {"name": "Startup founder", "expected_score": 40},
]

for lead in test_leads:
    score = ai_service.score_lead(lead)
    assert abs(score - lead['expected_score']) < 15  # Within 15 points
```

---

## Monitoring & Analytics

### Track AI Metrics
- Average response time per feature
- Token usage trending
- Error rates
- User satisfaction with AI results
- Cache hit rate

### Continuous Improvement
- Collect user feedback on AI recommendations
- A/B test different prompt versions
- Retrain on company-specific data over time
