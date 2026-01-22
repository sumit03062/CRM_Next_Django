-- AI-Powered CRM Database Schema
-- PostgreSQL 14+ (Supabase)
-- Row-Level Security (RLS) enabled per table

-- ============================================================
-- 1. CORE TABLES - Companies & Users
-- ============================================================

CREATE TABLE companies (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  name VARCHAR(255) NOT NULL,
  website VARCHAR(255),
  industry VARCHAR(100),
  timezone VARCHAR(50) DEFAULT 'UTC',
  currency VARCHAR(3) DEFAULT 'USD',
  owner_id UUID,
  subscription_plan VARCHAR(50) DEFAULT 'free',
  max_users INT DEFAULT 5,
  max_leads INT DEFAULT 1000,
  ai_tokens_monthly INT DEFAULT 10000,
  ai_tokens_used INT DEFAULT 0,
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP,
  CONSTRAINT fk_owner FOREIGN KEY (owner_id) REFERENCES users(id)
);

CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  email VARCHAR(255) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  first_name VARCHAR(100),
  last_name VARCHAR(100),
  phone VARCHAR(20),
  role VARCHAR(50) NOT NULL DEFAULT 'sales_exec',
  -- Roles: admin, manager, sales_exec
  is_active BOOLEAN DEFAULT TRUE,
  last_login TIMESTAMP,
  email_verified BOOLEAN DEFAULT FALSE,
  email_verified_at TIMESTAMP,
  password_reset_token VARCHAR(255),
  password_reset_expires TIMESTAMP,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  UNIQUE(company_id, email)
);

CREATE TABLE user_invitations (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  email VARCHAR(255) NOT NULL,
  role VARCHAR(50) DEFAULT 'sales_exec',
  invited_by UUID NOT NULL,
  token VARCHAR(255) UNIQUE NOT NULL,
  expires_at TIMESTAMP NOT NULL,
  accepted_at TIMESTAMP,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  CONSTRAINT fk_invited_by FOREIGN KEY (invited_by) REFERENCES users(id)
);

-- ============================================================
-- 2. CRM CORE TABLES - Leads, Customers, Contacts
-- ============================================================

CREATE TABLE customers (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  name VARCHAR(255) NOT NULL,
  website VARCHAR(255),
  industry VARCHAR(100),
  owner_id UUID,
  status VARCHAR(50) DEFAULT 'active',
  -- Status: active, inactive, prospect, customer
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP,
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  CONSTRAINT fk_owner FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE contacts (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  customer_id UUID NOT NULL,
  first_name VARCHAR(100) NOT NULL,
  last_name VARCHAR(100),
  designation VARCHAR(100),
  email VARCHAR(255),
  phone VARCHAR(20),
  phone_country_code VARCHAR(5),
  is_primary BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP,
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  CONSTRAINT fk_customer FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE
);

CREATE TABLE leads (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  customer_id UUID,
  -- NULL if not yet a customer
  first_name VARCHAR(100) NOT NULL,
  last_name VARCHAR(100),
  email VARCHAR(255),
  phone VARCHAR(20),
  company_name VARCHAR(255),
  industry VARCHAR(100),
  title VARCHAR(100),
  
  -- Lead Details
  status VARCHAR(50) DEFAULT 'new',
  -- Statuses: new, contacted, qualified, proposal, won, lost, archived
  source VARCHAR(50),
  -- Sources: website, api, form, referral, ads, organic, manual
  owner_id UUID NOT NULL,
  
  -- AI Lead Intelligence
  ai_score INT DEFAULT NULL,
  -- 0-100 score
  priority VARCHAR(20) DEFAULT NULL,
  -- hot, warm, cold
  qualification_status VARCHAR(20),
  -- qualified, disqualified, pending
  is_duplicate BOOLEAN DEFAULT FALSE,
  duplicate_of UUID,
  
  -- Additional Info
  estimated_value DECIMAL(12, 2),
  currency VARCHAR(3) DEFAULT 'USD',
  notes TEXT,
  is_archived BOOLEAN DEFAULT FALSE,
  converted_to_customer_at TIMESTAMP,
  
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP,
  
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  CONSTRAINT fk_customer FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE SET NULL,
  CONSTRAINT fk_owner FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE SET NULL,
  CONSTRAINT fk_duplicate_of FOREIGN KEY (duplicate_of) REFERENCES leads(id) ON DELETE SET NULL
);

-- ============================================================
-- 3. DEAL MANAGEMENT TABLES
-- ============================================================

CREATE TABLE deal_stages (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  name VARCHAR(100) NOT NULL,
  order INT,
  probability INT DEFAULT 50,
  -- Win probability for this stage
  color VARCHAR(7),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  UNIQUE(company_id, name)
);

CREATE TABLE deals (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  customer_id UUID NOT NULL,
  title VARCHAR(255) NOT NULL,
  description TEXT,
  
  -- Deal Details
  stage_id UUID,
  value DECIMAL(12, 2) NOT NULL,
  currency VARCHAR(3) DEFAULT 'USD',
  probability INT DEFAULT 50,
  -- 0-100
  expected_close_date DATE,
  owner_id UUID NOT NULL,
  
  -- AI Deal Intelligence
  risk_score INT DEFAULT NULL,
  -- 0-100 risk (0=low, 100=high)
  risk_level VARCHAR(20),
  -- low, medium, high
  forecast_value DECIMAL(12, 2),
  -- Weighted value based on probability
  days_inactive INT DEFAULT 0,
  missed_follow_ups INT DEFAULT 0,
  
  -- Status
  is_won BOOLEAN DEFAULT FALSE,
  won_at TIMESTAMP,
  is_lost BOOLEAN DEFAULT FALSE,
  lost_at TIMESTAMP,
  lost_reason VARCHAR(255),
  
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP,
  
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  CONSTRAINT fk_customer FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE,
  CONSTRAINT fk_stage FOREIGN KEY (stage_id) REFERENCES deal_stages(id) ON DELETE SET NULL,
  CONSTRAINT fk_owner FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE SET NULL
);

-- ============================================================
-- 4. TASK & ACTIVITY MANAGEMENT
-- ============================================================

CREATE TABLE tasks (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  title VARCHAR(255) NOT NULL,
  description TEXT,
  
  -- Task Details
  assigned_to UUID NOT NULL,
  created_by UUID,
  priority VARCHAR(50) DEFAULT 'normal',
  -- high, normal, low
  status VARCHAR(50) DEFAULT 'open',
  -- open, completed, cancelled
  
  -- Linking
  lead_id UUID,
  deal_id UUID,
  customer_id UUID,
  
  -- Dates
  due_date TIMESTAMP,
  reminded_at TIMESTAMP,
  completed_at TIMESTAMP,
  is_ai_generated BOOLEAN DEFAULT FALSE,
  
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP,
  
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  CONSTRAINT fk_assigned_to FOREIGN KEY (assigned_to) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_created_by FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL,
  CONSTRAINT fk_lead FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE CASCADE,
  CONSTRAINT fk_deal FOREIGN KEY (deal_id) REFERENCES deals(id) ON DELETE CASCADE,
  CONSTRAINT fk_customer FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE
);

CREATE TABLE activities (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  user_id UUID NOT NULL,
  
  -- Activity Details
  activity_type VARCHAR(50) NOT NULL,
  -- call, meeting, email, note
  title VARCHAR(255),
  description TEXT,
  content TEXT,
  
  -- Linking (one of these should be set)
  lead_id UUID,
  deal_id UUID,
  customer_id UUID,
  contact_id UUID,
  
  -- Activity Metadata
  duration_minutes INT,
  -- For calls/meetings
  attendees TEXT,
  -- JSON array of names/emails
  ai_summary TEXT,
  -- AI-generated summary
  ai_action_items TEXT,
  -- AI-extracted action items (JSON)
  next_steps TEXT,
  -- AI-suggested next steps
  
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP,
  
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_lead FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE CASCADE,
  CONSTRAINT fk_deal FOREIGN KEY (deal_id) REFERENCES deals(id) ON DELETE CASCADE,
  CONSTRAINT fk_customer FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE,
  CONSTRAINT fk_contact FOREIGN KEY (contact_id) REFERENCES contacts(id) ON DELETE CASCADE
);

-- ============================================================
-- 5. NOTES & ATTACHMENTS
-- ============================================================

CREATE TABLE notes (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  user_id UUID NOT NULL,
  content TEXT NOT NULL,
  
  -- Linking
  lead_id UUID,
  deal_id UUID,
  customer_id UUID,
  activity_id UUID,
  
  is_internal BOOLEAN DEFAULT TRUE,
  is_ai_generated BOOLEAN DEFAULT FALSE,
  
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP,
  
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_lead FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE CASCADE,
  CONSTRAINT fk_deal FOREIGN KEY (deal_id) REFERENCES deals(id) ON DELETE CASCADE,
  CONSTRAINT fk_customer FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE,
  CONSTRAINT fk_activity FOREIGN KEY (activity_id) REFERENCES activities(id) ON DELETE CASCADE
);

CREATE TABLE attachments (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  user_id UUID NOT NULL,
  
  -- File Details
  file_name VARCHAR(255) NOT NULL,
  file_path VARCHAR(500) NOT NULL,
  -- S3 or similar storage path
  file_type VARCHAR(50),
  -- pdf, image, document, etc.
  file_size INT,
  -- in bytes
  
  -- Linking
  lead_id UUID,
  deal_id UUID,
  customer_id UUID,
  note_id UUID,
  
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP,
  
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_lead FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE CASCADE,
  CONSTRAINT fk_deal FOREIGN KEY (deal_id) REFERENCES deals(id) ON DELETE CASCADE,
  CONSTRAINT fk_customer FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE,
  CONSTRAINT fk_note FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE
);

-- ============================================================
-- 6. AI SERVICE TABLES
-- ============================================================

CREATE TABLE ai_requests (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  user_id UUID,
  -- NULL for async Celery tasks
  
  -- Request Details
  feature_type VARCHAR(50) NOT NULL,
  -- lead_scoring, deal_risk, email_generation, etc.
  prompt TEXT,
  context_data JSONB,
  -- Structured input data
  
  -- Response
  response_data JSONB,
  -- Structured AI response
  tokens_used INT,
  processing_time_ms INT,
  
  -- Linking
  lead_id UUID,
  deal_id UUID,
  activity_id UUID,
  
  status VARCHAR(50) DEFAULT 'completed',
  -- completed, error, pending
  error_message TEXT,
  
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
  CONSTRAINT fk_lead FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE CASCADE,
  CONSTRAINT fk_deal FOREIGN KEY (deal_id) REFERENCES deals(id) ON DELETE CASCADE,
  CONSTRAINT fk_activity FOREIGN KEY (activity_id) REFERENCES activities(id) ON DELETE CASCADE
);

CREATE TABLE ai_cache (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  
  -- Cache Key & Value
  cache_key VARCHAR(500) NOT NULL,
  -- Hash of feature_type + context
  feature_type VARCHAR(50),
  response_data JSONB,
  
  expires_at TIMESTAMP,
  hit_count INT DEFAULT 0,
  
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  UNIQUE(company_id, cache_key)
);

CREATE TABLE ai_chat_messages (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  user_id UUID NOT NULL,
  
  -- Message Details
  role VARCHAR(20) NOT NULL,
  -- user, assistant
  content TEXT NOT NULL,
  
  -- Context
  conversation_id UUID,
  parent_message_id UUID,
  
  -- Processing
  processing_time_ms INT,
  tokens_used INT,
  
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ============================================================
-- 7. EMAIL TEMPLATE & COMMUNICATION
-- ============================================================

CREATE TABLE email_templates (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  
  -- Template Details
  name VARCHAR(255) NOT NULL,
  template_type VARCHAR(50),
  -- cold_outreach, follow_up, proposal, re_engagement
  subject VARCHAR(255),
  body TEXT,
  
  is_ai_generated BOOLEAN DEFAULT FALSE,
  is_default BOOLEAN DEFAULT FALSE,
  
  created_by UUID,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  CONSTRAINT fk_created_by FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE email_logs (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  
  -- Email Details
  from_email VARCHAR(255),
  to_email VARCHAR(255) NOT NULL,
  cc_emails TEXT,
  bcc_emails TEXT,
  subject VARCHAR(255),
  body TEXT,
  
  -- Status
  status VARCHAR(50) DEFAULT 'sent',
  -- sent, failed, bounced, opened, clicked
  sent_at TIMESTAMP,
  error_message TEXT,
  
  -- Linking
  lead_id UUID,
  deal_id UUID,
  contact_id UUID,
  user_id UUID,
  template_id UUID,
  
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  CONSTRAINT fk_lead FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE CASCADE,
  CONSTRAINT fk_deal FOREIGN KEY (deal_id) REFERENCES deals(id) ON DELETE CASCADE,
  CONSTRAINT fk_contact FOREIGN KEY (contact_id) REFERENCES contacts(id) ON DELETE CASCADE,
  CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_template FOREIGN KEY (template_id) REFERENCES email_templates(id) ON DELETE SET NULL
);

-- ============================================================
-- 8. AUDIT & COMPLIANCE
-- ============================================================

CREATE TABLE audit_logs (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  user_id UUID,
  
  -- Action Details
  action VARCHAR(50) NOT NULL,
  -- create, update, delete, access
  entity_type VARCHAR(50),
  -- lead, deal, customer, etc.
  entity_id UUID,
  
  -- Changes (before/after for updates)
  old_values JSONB,
  new_values JSONB,
  
  -- Request Details
  ip_address VARCHAR(50),
  user_agent TEXT,
  
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- ============================================================
-- 9. REPORTS & ANALYTICS
-- ============================================================

CREATE TABLE saved_reports (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  
  -- Report Details
  name VARCHAR(255) NOT NULL,
  report_type VARCHAR(50),
  -- leads_by_status, deals_by_stage, revenue_forecast, etc.
  
  -- Configuration
  filters JSONB,
  -- Saved filter configuration
  columns TEXT[],
  -- Selected columns
  
  created_by UUID,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  CONSTRAINT fk_created_by FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE report_exports (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  
  -- Export Details
  report_id UUID,
  export_type VARCHAR(10),
  -- csv, pdf
  file_path VARCHAR(500),
  
  created_by UUID,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  expires_at TIMESTAMP,
  
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  CONSTRAINT fk_report FOREIGN KEY (report_id) REFERENCES saved_reports(id) ON DELETE CASCADE,
  CONSTRAINT fk_created_by FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
);

-- ============================================================
-- 10. PAYMENT & SUBSCRIPTION
-- ============================================================

CREATE TABLE subscriptions (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  
  -- Subscription Details
  plan_name VARCHAR(50) NOT NULL,
  -- free, starter, professional, enterprise
  status VARCHAR(50) DEFAULT 'active',
  -- active, cancelled, suspended
  
  -- Billing
  current_period_start DATE,
  current_period_end DATE,
  cancel_at_period_end BOOLEAN DEFAULT FALSE,
  
  -- RazorPay Integration
  razorpay_subscription_id VARCHAR(255),
  razorpay_customer_id VARCHAR(255),
  
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  cancelled_at TIMESTAMP,
  
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE
);

CREATE TABLE payments (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_id UUID NOT NULL,
  subscription_id UUID,
  
  -- Payment Details
  amount DECIMAL(10, 2) NOT NULL,
  currency VARCHAR(3) DEFAULT 'INR',
  status VARCHAR(50) DEFAULT 'pending',
  -- pending, completed, failed, refunded
  
  -- RazorPay Integration
  razorpay_payment_id VARCHAR(255),
  razorpay_order_id VARCHAR(255),
  
  payment_date TIMESTAMP,
  invoice_number VARCHAR(50),
  
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
  CONSTRAINT fk_subscription FOREIGN KEY (subscription_id) REFERENCES subscriptions(id) ON DELETE SET NULL
);

-- ============================================================
-- 11. INDEXES FOR PERFORMANCE
-- ============================================================

-- User & Authentication Indexes
CREATE INDEX idx_users_company ON users(company_id);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);

-- Lead Indexes
CREATE INDEX idx_leads_company ON leads(company_id);
CREATE INDEX idx_leads_status ON leads(status);
CREATE INDEX idx_leads_owner ON leads(owner_id);
CREATE INDEX idx_leads_ai_score ON leads(ai_score DESC);
CREATE INDEX idx_leads_priority ON leads(priority);
CREATE INDEX idx_leads_created_at ON leads(created_at DESC);
CREATE INDEX idx_leads_email ON leads(email);
CREATE FULLTEXT INDEX idx_leads_fulltext ON leads(first_name, last_name, company_name, email);

-- Deal Indexes
CREATE INDEX idx_deals_company ON deals(company_id);
CREATE INDEX idx_deals_owner ON deals(owner_id);
CREATE INDEX idx_deals_stage ON deals(stage_id);
CREATE INDEX idx_deals_customer ON deals(customer_id);
CREATE INDEX idx_deals_is_won ON deals(is_won);
CREATE INDEX idx_deals_is_lost ON deals(is_lost);
CREATE INDEX idx_deals_created_at ON deals(created_at DESC);

-- Task Indexes
CREATE INDEX idx_tasks_company ON tasks(company_id);
CREATE INDEX idx_tasks_assigned_to ON tasks(assigned_to);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_due_date ON tasks(due_date);
CREATE INDEX idx_tasks_lead ON tasks(lead_id);
CREATE INDEX idx_tasks_deal ON tasks(deal_id);

-- Activity Indexes
CREATE INDEX idx_activities_company ON activities(company_id);
CREATE INDEX idx_activities_user ON activities(user_id);
CREATE INDEX idx_activities_type ON activities(activity_type);
CREATE INDEX idx_activities_lead ON activities(lead_id);
CREATE INDEX idx_activities_deal ON activities(deal_id);
CREATE INDEX idx_activities_created_at ON activities(created_at DESC);

-- Customer Indexes
CREATE INDEX idx_customers_company ON customers(company_id);
CREATE INDEX idx_customers_owner ON customers(owner_id);
CREATE INDEX idx_customers_status ON customers(status);

-- Contact Indexes
CREATE INDEX idx_contacts_company ON contacts(company_id);
CREATE INDEX idx_contacts_customer ON contacts(customer_id);
CREATE INDEX idx_contacts_email ON contacts(email);

-- AI Request Indexes
CREATE INDEX idx_ai_requests_company ON ai_requests(company_id);
CREATE INDEX idx_ai_requests_feature ON ai_requests(feature_type);
CREATE INDEX idx_ai_requests_created ON ai_requests(created_at DESC);

-- Audit Log Indexes
CREATE INDEX idx_audit_logs_company ON audit_logs(company_id);
CREATE INDEX idx_audit_logs_user ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX idx_audit_logs_created ON audit_logs(created_at DESC);

-- ============================================================
-- 12. FUNCTIONS & TRIGGERS
-- ============================================================

-- Auto-update timestamp
CREATE OR REPLACE FUNCTION update_timestamp()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = CURRENT_TIMESTAMP;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_users_timestamp BEFORE UPDATE ON users
  FOR EACH ROW EXECUTE FUNCTION update_timestamp();

CREATE TRIGGER trigger_leads_timestamp BEFORE UPDATE ON leads
  FOR EACH ROW EXECUTE FUNCTION update_timestamp();

CREATE TRIGGER trigger_deals_timestamp BEFORE UPDATE ON deals
  FOR EACH ROW EXECUTE FUNCTION update_timestamp();

CREATE TRIGGER trigger_customers_timestamp BEFORE UPDATE ON customers
  FOR EACH ROW EXECUTE FUNCTION update_timestamp();

CREATE TRIGGER trigger_tasks_timestamp BEFORE UPDATE ON tasks
  FOR EACH ROW EXECUTE FUNCTION update_timestamp();

CREATE TRIGGER trigger_ai_cache_timestamp BEFORE UPDATE ON ai_cache
  FOR EACH ROW EXECUTE FUNCTION update_timestamp();

-- ============================================================
-- 13. ROW-LEVEL SECURITY (RLS) POLICIES
-- ============================================================

-- Enable RLS on all tables
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE leads ENABLE ROW LEVEL SECURITY;
ALTER TABLE deals ENABLE ROW LEVEL SECURITY;
ALTER TABLE customers ENABLE ROW LEVEL SECURITY;
ALTER TABLE contacts ENABLE ROW LEVEL SECURITY;
ALTER TABLE tasks ENABLE ROW LEVEL SECURITY;
ALTER TABLE activities ENABLE ROW LEVEL SECURITY;
ALTER TABLE notes ENABLE ROW LEVEL SECURITY;
ALTER TABLE attachments ENABLE ROW LEVEL SECURITY;
ALTER TABLE email_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai_requests ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;

-- Sample RLS Policy: Users see only their company data
CREATE POLICY rls_users_company ON users
  USING (company_id = current_setting('app.current_company_id')::uuid);

CREATE POLICY rls_leads_company ON leads
  USING (company_id = current_setting('app.current_company_id')::uuid);

CREATE POLICY rls_leads_owner ON leads
  USING (
    owner_id = current_setting('app.current_user_id')::uuid
    OR (SELECT role FROM users WHERE id = current_setting('app.current_user_id')::uuid) IN ('admin', 'manager')
  );

-- Similar policies for deals, tasks, etc.
-- Set app.current_company_id and app.current_user_id in Django middleware

-- ============================================================
-- 14. DEFAULT DATA
-- ============================================================

-- Insert default deal stages for new companies
-- This should be done in Django signals or management commands
