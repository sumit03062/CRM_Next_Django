// Types for the entire CRM application

export interface User {
  id: string
  email: string
  first_name: string
  last_name: string
  full_name: string
  phone?: string
  role: 'admin' | 'manager' | 'sales_exec'
  is_active: boolean
  email_verified: boolean
  created_at: string
  updated_at: string
}

export interface AuthResponse {
  user: User
  access: string
  refresh: string
}

export interface Lead {
  id: string
  title: string
  company_name: string
  email: string
  phone?: string
  status: 'new' | 'qualified' | 'negotiating' | 'converted' | 'lost'
  priority: 'hot' | 'warm' | 'cold'
  score: number
  qualified: boolean
  qualification_reason?: string
  source: string
  owner_id: string
  owner_name?: string
  is_duplicate: boolean
  created_at: string
  updated_at: string
  next_action?: string
  [key: string]: any
}

export interface Customer {
  id: string
  name: string
  email?: string
  website?: string
  industry?: string
  owner_id: string
  owner_name?: string
  created_at: string
  updated_at: string
}

export interface Contact {
  id: string
  first_name: string
  last_name: string
  email: string
  phone?: string
  designation?: string
  is_primary: boolean
  customer_id: string
  created_at: string
  updated_at: string
}

export interface Deal {
  id: string
  title: string
  customer_id: string
  customer_name?: string
  value: number
  probability: number
  stage_id: string
  stage_name?: string
  owner_id: string
  owner_name?: string
  expected_close_date: string
  risk_level: 'low' | 'medium' | 'high'
  risk_score: number
  status: 'active' | 'won' | 'lost'
  created_at: string
  updated_at: string
  [key: string]: any
}

export interface DealStage {
  id: string
  name: string
  probability: number
  order: number
}

export interface Task {
  id: string
  title: string
  description?: string
  status: 'open' | 'completed' | 'cancelled'
  priority: 'high' | 'normal' | 'low'
  due_date: string
  assigned_to_id: string
  assigned_to_name?: string
  related_entity_type?: 'lead' | 'deal' | 'customer'
  related_entity_id?: string
  is_ai_generated: boolean
  created_at: string
  updated_at: string
}

export interface Activity {
  id: string
  type: 'call' | 'meeting' | 'email' | 'note'
  title: string
  description: string
  related_entity_type: 'lead' | 'deal' | 'customer'
  related_entity_id: string
  created_by_id: string
  created_by_name?: string
  ai_summary?: string
  action_items?: string[]
  next_steps?: string
  created_at: string
  updated_at: string
}

export interface Note {
  id: string
  content: string
  related_entity_type: 'lead' | 'deal' | 'customer' | 'contact'
  related_entity_id: string
  created_by_id: string
  created_by_name?: string
  created_at: string
  updated_at: string
}

export interface EmailTemplate {
  id: string
  name: string
  template_type: 'cold_outreach' | 'follow_up' | 'proposal' | 're_engagement'
  subject: string
  body: string
  is_ai_generated: boolean
}

export interface AIResponse {
  score?: number
  priority?: string
  reasoning?: string
  qualified?: boolean
  confidence?: number
  duplicates?: Lead[]
  email_subject?: string
  email_body?: string
  summary?: string
  action_items?: string[]
  next_steps?: string
  risk_level?: string
  risk_score?: number
  recovery_actions?: string[]
  forecast_value?: number
  [key: string]: any
}

export interface PaginatedResponse<T> {
  count: number
  next?: string
  previous?: string
  results: T[]
}

export interface ErrorResponse {
  detail?: string
  [key: string]: any
}

export interface DashboardStats {
  total_leads: number
  total_deals: number
  total_revenue: number
  active_users: number
  at_risk_deals: number
  hot_leads: number
}

export interface ReportData {
  category: string
  value: number
  percentage?: number
}

export interface FilterOptions {
  status?: string
  owner_id?: string
  priority?: string
  stage_id?: string
  date_from?: string
  date_to?: string
  search?: string
  [key: string]: any
}
