# docs/TESTING.md
# Testing Guide

## Backend Testing

### Unit Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest backend/apps/crm/tests/test_models.py

# Run with coverage
pytest --cov=apps

# Run with verbose output
pytest -v

# Run specific test
pytest backend/apps/crm/tests/test_models.py::TestLeadModel::test_lead_scoring
```

### Test Examples

#### Model Tests
```python
# backend/apps/crm/tests/test_models.py

import pytest
from django.test import TestCase
from apps.crm.models import Company, User, Lead, Deal


class TestLeadModel(TestCase):
    def setUp(self):
        self.company = Company.objects.create(
            name="Test Company",
            subscription_plan="starter"
        )
        self.user = User.objects.create_user(
            company=self.company,
            email="sales@test.com",
            password="testpass123"
        )
    
    def test_create_lead(self):
        """Test creating a lead"""
        lead = Lead.objects.create(
            company=self.company,
            first_name="John",
            last_name="Doe",
            email="john@example.com",
            owner=self.user
        )
        
        self.assertEqual(lead.first_name, "John")
        self.assertEqual(lead.status, "new")
        self.assertIsNone(lead.ai_score)
    
    def test_lead_scoring(self):
        """Test lead score calculation"""
        lead = Lead.objects.create(
            company=self.company,
            first_name="Jane",
            last_name="Smith",
            email="jane@techcorp.com",
            company_name="Tech Corp",
            owner=self.user,
            ai_score=85,
            priority="hot"
        )
        
        self.assertEqual(lead.ai_score, 85)
        self.assertEqual(lead.priority, "hot")
    
    def test_convert_to_customer(self):
        """Test converting lead to customer"""
        lead = Lead.objects.create(
            company=self.company,
            first_name="Jane",
            last_name="Smith",
            company_name="Tech Corp",
            owner=self.user
        )
        
        lead.convert_to_customer()
        lead.refresh_from_db()
        
        self.assertIsNotNone(lead.customer)
        self.assertEqual(lead.status, "won")
        self.assertIsNotNone(lead.converted_to_customer_at)


class TestDealModel(TestCase):
    def setUp(self):
        self.company = Company.objects.create(name="Test Company")
        self.customer = Customer.objects.create(
            company=self.company,
            name="Test Customer"
        )
        self.user = User.objects.create_user(
            company=self.company,
            email="sales@test.com",
            password="testpass123"
        )
        self.stage = DealStage.objects.create(
            company=self.company,
            name="Proposal",
            probability=60
        )
    
    def test_forecast_value_calculation(self):
        """Test forecast value calculation"""
        deal = Deal.objects.create(
            company=self.company,
            customer=self.customer,
            title="Enterprise Deal",
            value=100000,
            probability=75,
            stage=self.stage,
            owner=self.user
        )
        
        forecast = deal.calculate_forecast_value()
        expected = 100000 * 0.75
        
        self.assertEqual(forecast, expected)
    
    def test_mark_deal_won(self):
        """Test marking deal as won"""
        deal = Deal.objects.create(
            company=self.company,
            customer=self.customer,
            title="Enterprise Deal",
            value=100000,
            owner=self.user
        )
        
        deal.mark_won()
        deal.refresh_from_db()
        
        self.assertTrue(deal.is_won)
        self.assertFalse(deal.is_lost)
        self.assertIsNotNone(deal.won_at)
```

#### API Tests
```python
# backend/apps/crm/tests/test_views.py

import pytest
from rest_framework.test import APITestCase, APIClient
from apps.crm.models import Company, User, Lead


class TestLeadAPI(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.company = Company.objects.create(name="Test Company")
        self.user = User.objects.create_user(
            company=self.company,
            email="user@test.com",
            password="testpass123"
        )
        self.client.force_authenticate(user=self.user)
    
    def test_list_leads(self):
        """Test listing leads"""
        Lead.objects.create(
            company=self.company,
            first_name="John",
            last_name="Doe",
            owner=self.user
        )
        
        response = self.client.get('/api/leads/')
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_create_lead(self):
        """Test creating a lead"""
        data = {
            "first_name": "Jane",
            "last_name": "Smith",
            "email": "jane@example.com",
            "company_name": "Tech Corp",
            "owner": self.user.id
        }
        
        response = self.client.post('/api/leads/', data)
        
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Lead.objects.count(), 1)
    
    def test_filter_leads_by_status(self):
        """Test filtering leads by status"""
        Lead.objects.create(
            company=self.company,
            first_name="John",
            status="new",
            owner=self.user
        )
        Lead.objects.create(
            company=self.company,
            first_name="Jane",
            status="qualified",
            owner=self.user
        )
        
        response = self.client.get('/api/leads/?status=qualified')
        
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['first_name'], "Jane")
    
    def test_score_lead(self):
        """Test AI scoring a lead"""
        lead = Lead.objects.create(
            company=self.company,
            first_name="John",
            owner=self.user
        )
        
        response = self.client.post(f'/api/leads/{lead.id}/score_lead/')
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('score', response.data)
        self.assertIn('priority', response.data)


class TestPermissions(APITestCase):
    """Test RBAC permissions"""
    
    def setUp(self):
        self.client = APIClient()
        self.company1 = Company.objects.create(name="Company 1")
        self.company2 = Company.objects.create(name="Company 2")
        
        self.admin = User.objects.create_user(
            company=self.company1,
            email="admin@company1.com",
            password="pass123",
            role="admin"
        )
        
        self.sales_exec = User.objects.create_user(
            company=self.company1,
            email="sales@company1.com",
            password="pass123",
            role="sales_exec"
        )
        
        self.other_user = User.objects.create_user(
            company=self.company2,
            email="user@company2.com",
            password="pass123"
        )
        
        self.lead = Lead.objects.create(
            company=self.company1,
            first_name="John",
            owner=self.sales_exec
        )
    
    def test_user_can_only_see_company_data(self):
        """Test users only see their company's data"""
        self.client.force_authenticate(user=self.other_user)
        
        response = self.client.get('/api/leads/')
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['results']), 0)
    
    def test_sales_exec_can_only_modify_own_leads(self):
        """Test sales exec can't modify other's leads"""
        other_lead = Lead.objects.create(
            company=self.company1,
            first_name="Jane",
            owner=self.admin
        )
        
        self.client.force_authenticate(user=self.sales_exec)
        
        response = self.client.put(
            f'/api/leads/{other_lead.id}/',
            {"status": "qualified"}
        )
        
        self.assertEqual(response.status_code, 403)
    
    def test_admin_can_modify_any_lead(self):
        """Test admin can modify any lead"""
        self.client.force_authenticate(user=self.admin)
        
        response = self.client.put(
            f'/api/leads/{self.lead.id}/',
            {"status": "qualified"}
        )
        
        self.assertEqual(response.status_code, 200)
```

### Integration Tests

```python
# backend/apps/crm/tests/test_integration.py

class TestLeadScoringWorkflow(TestCase):
    """Test end-to-end lead scoring workflow"""
    
    def setUp(self):
        self.company = Company.objects.create(name="Test Company")
        self.user = User.objects.create_user(
            company=self.company,
            email="sales@test.com",
            password="testpass123"
        )
    
    @patch('apps.ai.service.openai.ChatCompletion.create')
    def test_lead_scoring_workflow(self, mock_openai):
        """Test creating lead and auto-scoring"""
        mock_openai.return_value = MagicMock(
            choices=[MagicMock(message=MagicMock(content=json.dumps({
                "score": 85,
                "priority": "hot",
                "reasoning": "Good fit",
                "suggested_action": "Demo"
            })))],
            usage=MagicMock(total_tokens=100)
        )
        
        # Create lead
        lead = Lead.objects.create(
            company=self.company,
            first_name="John",
            email="john@company.com",
            owner=self.user
        )
        
        # Score lead
        ai_service = AIService(self.company, self.user.id)
        result = ai_service.score_lead(lead)
        
        # Update lead
        lead.ai_score = result['score']
        lead.priority = result['priority']
        lead.save()
        
        # Verify
        lead.refresh_from_db()
        self.assertEqual(lead.ai_score, 85)
        self.assertEqual(lead.priority, "hot")
```

---

## Frontend Testing

### Jest Unit Tests

```bash
# Run all tests
npm test

# Run in watch mode
npm run test:watch

# Run with coverage
npm run test:coverage
```

### Test Examples

#### Component Tests
```tsx
// frontend/__tests__/components/LeadCard.test.tsx

import { render, screen } from '@testing-library/react'
import { LeadCard } from '@/components/crm/LeadCard'

describe('LeadCard', () => {
  const mockLead = {
    id: '123',
    firstName: 'John',
    lastName: 'Doe',
    email: 'john@example.com',
    status: 'new',
    aiScore: 85,
    priority: 'hot'
  }

  test('renders lead information', () => {
    render(<LeadCard lead={mockLead} />)
    
    expect(screen.getByText('John Doe')).toBeInTheDocument()
    expect(screen.getByText('john@example.com')).toBeInTheDocument()
  })

  test('displays AI score correctly', () => {
    render(<LeadCard lead={mockLead} />)
    
    expect(screen.getByText('Score: 85')).toBeInTheDocument()
  })

  test('shows priority badge', () => {
    render(<LeadCard lead={mockLead} />)
    
    const badge = screen.getByText('hot')
    expect(badge).toHaveClass('badge-hot')
  })
})
```

#### Hook Tests
```tsx
// frontend/__tests__/hooks/useLeads.test.ts

import { renderHook, waitFor } from '@testing-library/react'
import { useLeads } from '@/hooks/useLeads'
import * as api from '@/lib/api-client'

jest.mock('@/lib/api-client')

describe('useLeads', () => {
  test('fetches leads successfully', async () => {
    const mockLeads = [
      { id: '1', firstName: 'John' },
      { id: '2', firstName: 'Jane' }
    ]
    
    jest.spyOn(api, 'apiClient').mockReturnValue({
      getLeads: jest.fn().mockResolvedValue({ data: mockLeads })
    })
    
    const { result } = renderHook(() => useLeads())
    
    await waitFor(() => {
      expect(result.current.data).toEqual(mockLeads)
    })
  })

  test('handles error state', async () => {
    jest.spyOn(api, 'apiClient').mockReturnValue({
      getLeads: jest.fn().mockRejectedValue(new Error('API Error'))
    })
    
    const { result } = renderHook(() => useLeads())
    
    await waitFor(() => {
      expect(result.current.isError).toBe(true)
    })
  })
})
```

---

## E2E Testing (Cypress)

```bash
# Install Cypress
npm install --save-dev cypress

# Open Cypress
npx cypress open

# Run headless
npx cypress run
```

### E2E Test Example
```typescript
// frontend/cypress/e2e/lead-workflow.cy.ts

describe('Lead Management Workflow', () => {
  beforeEach(() => {
    cy.login('sales@company.com', 'password123')
    cy.visit('/leads')
  })

  it('should create and score a lead', () => {
    // Click create button
    cy.get('[data-testid="create-lead-btn"]').click()
    
    // Fill form
    cy.get('input[name="firstName"]').type('John')
    cy.get('input[name="lastName"]').type('Doe')
    cy.get('input[name="email"]').type('john@company.com')
    cy.get('input[name="company"]').type('Tech Corp')
    
    // Submit
    cy.get('button[type="submit"]').click()
    
    // Verify lead created
    cy.contains('John Doe').should('be.visible')
    
    // Score lead
    cy.get('[data-testid="score-btn"]').click()
    cy.wait('@scoreLeadApi')
    
    // Verify score displayed
    cy.contains('Score: 85').should('be.visible')
    cy.contains('Hot').should('be.visible')
  })

  it('should filter leads by status', () => {
    cy.get('[data-testid="filter-status"]').click()
    cy.get('[data-value="qualified"]').click()
    
    cy.get('[data-testid="lead-card"]').each(card => {
      cy.wrap(card).contains('Qualified')
    })
  })
})
```

---

## Performance Testing

### Load Testing with Locust
```python
# backend/tests/locustfile.py

from locust import HttpUser, task, between

class CRMUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        response = self.client.post('/api/auth/login/', json={
            'email': 'user@test.com',
            'password': 'password123'
        })
        self.token = response.json()['access']
        self.client.headers.update({'Authorization': f'Bearer {self.token}'})
    
    @task(1)
    def list_leads(self):
        self.client.get('/api/leads/')
    
    @task(2)
    def view_lead(self):
        self.client.get(f'/api/leads/1/')
    
    @task(1)
    def score_lead(self):
        self.client.post('/api/leads/1/score_lead/')
```

```bash
locust -f tests/locustfile.py
# Open http://localhost:8089
```

---

## Test Coverage

```bash
# Generate coverage report
pytest --cov=apps --cov-report=html

# View report
open htmlcov/index.html
```

### Coverage Targets
- Line coverage: >80%
- Branch coverage: >75%
- Critical paths: 100%

---

## Continuous Integration

### GitHub Actions Test Workflow
```yaml
# .github/workflows/test.yml

name: Tests

on: [push, pull_request]

jobs:
  backend-tests:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:14
        env:
          POSTGRES_PASSWORD: postgres
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    
    steps:
    - uses: actions/checkout@v3
    - uses: actions/setup-python@v4
      with:
        python-version: '3.10'
    
    - name: Install dependencies
      run: pip install -r backend/requirements.txt
    
    - name: Run tests
      run: pytest --cov=apps
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3

  frontend-tests:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - uses: actions/setup-node@v3
      with:
        node-version: '18'
    
    - name: Install dependencies
      run: cd frontend && npm ci
    
    - name: Run tests
      run: cd frontend && npm run test
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
```

---

## Manual Testing Checklist

### User Registration & Auth
- [ ] Register new account
- [ ] Login with correct credentials
- [ ] Login fails with wrong password
- [ ] Forgot password flow
- [ ] Token refresh on expiry
- [ ] Logout clears session

### Lead Management
- [ ] Create lead
- [ ] Edit lead details
- [ ] Search leads
- [ ] Filter by status/priority
- [ ] AI score lead
- [ ] Qualify/disqualify lead
- [ ] Detect duplicates
- [ ] Convert to customer

### Deal Management
- [ ] Create deal
- [ ] Move deal between stages (Kanban)
- [ ] Assess deal risk
- [ ] Mark as won/lost
- [ ] View revenue forecast
- [ ] Check pipeline health

### AI Features
- [ ] Generate cold email
- [ ] Generate follow-up email
- [ ] Activity summarization
- [ ] Chat with AI assistant
- [ ] Natural language queries

### Admin Functions
- [ ] Manage users (create/edit/delete)
- [ ] Set role permissions
- [ ] Configure deal stages
- [ ] View audit logs
- [ ] System settings

### Mobile Responsiveness
- [ ] Test on mobile (375px)
- [ ] Test on tablet (768px)
- [ ] Test on desktop (1920px)
- [ ] Touch interactions work
- [ ] Forms are usable

### Performance
- [ ] List loads <2 seconds
- [ ] Search responds instantly
- [ ] AI operations <5 seconds
- [ ] No memory leaks
- [ ] Mobile performance good

### Security
- [ ] Can't access other companies' data
- [ ] Can't modify others' leads as Sales Exec
- [ ] API requires authentication
- [ ] HTTPS enforced
- [ ] Rate limiting works
