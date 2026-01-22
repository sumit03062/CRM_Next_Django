# backend/apps/ai/service.py
"""
AI Service Layer - Integration with OpenAI GPT-4
Handles lead scoring, qualification, forecasting, email generation, etc.
"""

import json
import logging
from decimal import Decimal
from typing import Dict, Any, List, Tuple
from datetime import datetime, timedelta
import openai
from django.core.cache import cache
from django.conf import settings
from apps.crm.models import Lead, Deal, Company
from apps.crm.models_extended import Activity
from apps.ai.models import AIRequest, AICache


logger = logging.getLogger(__name__)


class AIService:
    """Main AI service for CRM features"""
    
    def __init__(self, company: Company, user_id: str = None):
        self.company = company
        self.user_id = user_id
        openai.api_key = settings.OPENAI_API_KEY
        self.model = "gpt-4-turbo-preview"
    
    def _check_token_quota(self, estimated_tokens: int = 100) -> bool:
        """Check if company has enough AI tokens"""
        remaining = self.company.get_ai_tokens_remaining()
        return remaining >= estimated_tokens
    
    def _log_request(self, feature_type: str, prompt: str, response: Dict, 
                    context_data: Dict = None, entity_id: str = None, 
                    tokens_used: int = 0) -> AIRequest:
        """Log AI request for audit trail"""
        ai_req = AIRequest.objects.create(
            company=self.company,
            user_id=self.user_id,
            feature_type=feature_type,
            prompt=prompt,
            context_data=context_data or {},
            response_data=response,
            tokens_used=tokens_used,
            entity_id=entity_id
        )
        
        # Update company token usage
        self.company.ai_tokens_used += tokens_used
        self.company.save()
        
        return ai_req
    
    def _cache_result(self, cache_key: str, result: Dict, ttl: int = 3600) -> None:
        """Cache AI result in Redis"""
        cache.set(f"ai_{cache_key}", result, ttl)
    
    def _get_cached_result(self, cache_key: str) -> Dict | None:
        """Get cached AI result"""
        return cache.get(f"ai_{cache_key}")
    
    # ====== LEAD SCORING ======
    
    def score_lead(self, lead: Lead) -> Dict[str, Any]:
        """
        Score a lead using AI
        Returns: {score: 0-100, priority: hot/warm/cold, reasoning: str}
        """
        cache_key = f"lead_score_{lead.id}"
        cached = self._get_cached_result(cache_key)
        if cached:
            return cached
        
        if not self._check_token_quota(150):
            logger.warning(f"Company {self.company.id} exceeded AI token quota")
            return {
                "score": 50,
                "priority": "warm",
                "reasoning": "Default scoring due to token limit"
            }
        
        prompt = self._build_lead_scoring_prompt(lead)
        
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a B2B lead scoring expert. Analyze leads and provide scores 0-100."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.3,
                max_tokens=300
            )
            
            content = response.choices[0].message.content
            result = json.loads(content)
            
            # Validate response
            result = self._validate_scoring_response(result)
            
            # Cache and log
            self._cache_result(cache_key, result)
            self._log_request(
                "lead_scoring",
                prompt,
                result,
                {"lead_id": str(lead.id)},
                str(lead.id),
                response.usage.total_tokens
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Lead scoring error: {str(e)}")
            return {
                "score": 50,
                "priority": "warm",
                "reasoning": "Error in scoring",
                "error": str(e)
            }
    
    def _build_lead_scoring_prompt(self, lead: Lead) -> str:
        """Build prompt for lead scoring"""
        return f"""
        Analyze and score this B2B lead on a scale of 0-100.
        
        Lead Information:
        - Name: {lead.full_name}
        - Email: {lead.email}
        - Company: {lead.company_name}
        - Industry: {lead.industry}
        - Title: {lead.title}
        - Source: {lead.get_source_display()}
        - Est. Value: ${lead.estimated_value if lead.estimated_value else 'Unknown'}
        - Created: {lead.created_at.strftime('%Y-%m-%d')}
        
        Scoring Criteria:
        1. Company size & industry fit
        2. Lead title/seniority
        3. Lead source quality
        4. Engagement signals
        5. Estimated deal value
        
        Response JSON:
        {{
            "score": <0-100>,
            "priority": "<hot|warm|cold>",
            "reasoning": "<brief explanation>",
            "suggested_action": "<next step>"
        }}
        """
    
    def _validate_scoring_response(self, response: Dict) -> Dict:
        """Validate AI scoring response"""
        try:
            score = int(response.get("score", 50))
            score = max(0, min(100, score))  # Clamp 0-100
            
            priority = response.get("priority", "warm").lower()
            if priority not in ["hot", "warm", "cold"]:
                priority = "warm"
            
            return {
                "score": score,
                "priority": priority,
                "reasoning": response.get("reasoning", ""),
                "suggested_action": response.get("suggested_action", "")
            }
        except Exception as e:
            logger.error(f"Response validation error: {e}")
            return {
                "score": 50,
                "priority": "warm",
                "reasoning": "Validation error",
                "suggested_action": ""
            }
    
    # ====== LEAD QUALIFICATION ======
    
    def qualify_lead(self, lead: Lead) -> Dict[str, Any]:
        """
        Qualify a lead using AI
        Returns: {is_qualified: bool, reasoning: str, suggested_action: str}
        """
        prompt = f"""
        Based on this lead profile, determine if it qualifies for our B2B SaaS CRM product.
        
        Lead:
        - Name: {lead.full_name}
        - Company: {lead.company_name}
        - Industry: {lead.industry}
        - Title: {lead.title}
        - Email: {lead.email}
        - Score: {lead.ai_score or 'Not scored'}
        
        Qualification Criteria:
        1. Is the company size appropriate (50+ employees)?
        2. Is the industry in our target markets?
        3. Does the title suggest decision-making authority?
        4. Are there positive engagement signals?
        
        Respond in JSON:
        {{
            "is_qualified": <true|false>,
            "confidence": <0-100>,
            "reasoning": "<explanation>",
            "suggested_action": "<recommendation>"
        }}
        """
        
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a B2B sales qualification expert."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.2,
                max_tokens=200
            )
            
            result = json.loads(response.choices[0].message.content)
            self._log_request("lead_qualification", prompt, result, {}, str(lead.id), response.usage.total_tokens)
            
            return result
        except Exception as e:
            logger.error(f"Qualification error: {e}")
            return {
                "is_qualified": False,
                "confidence": 0,
                "reasoning": "Error in qualification",
                "suggested_action": "Manual review required"
            }
    
    # ====== DUPLICATE DETECTION ======
    
    def detect_duplicates(self, lead: Lead) -> List[Dict[str, Any]]:
        """
        Detect potential duplicate leads
        Returns: [{lead_id, similarity_score, reason}]
        """
        # First try exact matches
        exact_duplicates = Lead.objects.filter(
            company=self.company,
            email=lead.email,
            deleted_at__isnull=True
        ).exclude(id=lead.id)[:5]
        
        if exact_duplicates:
            return [
                {
                    "lead_id": str(dup.id),
                    "similarity_score": 95,
                    "reason": "Same email address"
                }
                for dup in exact_duplicates
            ]
        
        # AI-based fuzzy matching for similar leads
        similar_leads = Lead.objects.filter(
            company=self.company,
            company_name__icontains=lead.company_name,
            deleted_at__isnull=True
        ).exclude(id=lead.id)[:10]
        
        duplicates = []
        for similar in similar_leads:
            similarity = self._calculate_similarity(lead, similar)
            if similarity > 0.7:
                duplicates.append({
                    "lead_id": str(similar.id),
                    "similarity_score": round(similarity * 100),
                    "reason": f"Similar company & details"
                })
        
        return sorted(duplicates, key=lambda x: x["similarity_score"], reverse=True)[:5]
    
    def _calculate_similarity(self, lead1: Lead, lead2: Lead) -> float:
        """Calculate similarity between two leads"""
        score = 0
        
        # Company name match
        if lead1.company_name and lead2.company_name:
            if lead1.company_name.lower() == lead2.company_name.lower():
                score += 0.4
            elif lead1.company_name.lower() in lead2.company_name.lower():
                score += 0.2
        
        # Email domain match
        if lead1.email and lead2.email:
            domain1 = lead1.email.split('@')[1] if '@' in lead1.email else ''
            domain2 = lead2.email.split('@')[1] if '@' in lead2.email else ''
            if domain1 and domain1 == domain2:
                score += 0.3
        
        # Title similarity
        if lead1.title and lead2.title:
            if lead1.title.lower() == lead2.title.lower():
                score += 0.3
        
        return min(score, 1.0)
    
    # ====== DEAL RISK ASSESSMENT ======
    
    def assess_deal_risk(self, deal: Deal) -> Dict[str, Any]:
        """
        Assess deal risk using AI
        Returns: {risk_score: 0-100, risk_level: low/medium/high, alerts: [], suggestions: []}
        """
        # Calculate inactivity days
        latest_activity = Activity.objects.filter(deal=deal).latest('created_at', default=None)
        days_inactive = (datetime.now() - latest_activity.created_at).days if latest_activity else 999
        
        prompt = f"""
        Assess the risk level for this B2B sales deal.
        
        Deal Information:
        - Title: {deal.title}
        - Customer: {deal.customer.name}
        - Value: ${deal.value}
        - Probability: {deal.probability}%
        - Stage: {deal.stage.name if deal.stage else 'Unknown'}
        - Expected Close: {deal.expected_close_date or 'Not set'}
        - Days Inactive: {days_inactive}
        - Created: {deal.created_at.strftime('%Y-%m-%d')}
        - Days in Stage: {(datetime.now().date() - deal.created_at.date()).days}
        
        Risk Factors:
        1. Deal stalled (days inactive)
        2. Probability too low for stage
        3. Close date approaching without progress
        4. Deal value consistency
        
        Respond in JSON:
        {{
            "risk_score": <0-100>,
            "risk_level": "<low|medium|high>",
            "alerts": ["<alert1>", "<alert2>"],
            "recovery_suggestions": ["<action1>", "<action2>"]
        }}
        """
        
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a B2B sales risk analyst."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.2,
                max_tokens=300
            )
            
            result = json.loads(response.choices[0].message.content)
            self._log_request("deal_risk_assessment", prompt, result, {}, str(deal.id), response.usage.total_tokens)
            
            return result
        except Exception as e:
            logger.error(f"Risk assessment error: {e}")
            return {
                "risk_score": 50,
                "risk_level": "medium",
                "alerts": ["Error in assessment"],
                "recovery_suggestions": ["Manual review recommended"]
            }
    
    # ====== EMAIL GENERATION ======
    
    def generate_email(self, template_type: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate email using AI
        template_type: cold_outreach, follow_up, proposal, re_engagement
        context: {lead, deal, recipient_name, company_name, deal_value, etc.}
        """
        prompt = self._build_email_prompt(template_type, context)
        
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert B2B sales email copywriter. Write personalized, compelling emails."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.7,
                max_tokens=400
            )
            
            result = json.loads(response.choices[0].message.content)
            self._log_request("email_generation", prompt, result, context, tokens_used=response.usage.total_tokens)
            
            return {
                "subject": result.get("subject", ""),
                "body": result.get("body", ""),
                "template_type": template_type
            }
        except Exception as e:
            logger.error(f"Email generation error: {e}")
            return {
                "subject": "Error generating email",
                "body": "Please try again or compose manually.",
                "error": str(e)
            }
    
    def _build_email_prompt(self, template_type: str, context: Dict) -> str:
        """Build prompt for email generation"""
        recipient = context.get("recipient_name", "there")
        company = context.get("company_name", "your company")
        
        prompts = {
            "cold_outreach": f"""
            Write a compelling cold outreach email to {recipient} at {company}.
            
            Context:
            - Goal: Introduce our AI-powered CRM to {company}
            - Tone: Professional, friendly, brief
            - Include: Problem statement, brief solution, soft CTA
            
            Respond in JSON:
            {{"subject": "<subject>", "body": "<email_body>"}}
            """,
            
            "follow_up": f"""
            Write a follow-up email to {recipient}.
            
            Context:
            - Goal: Re-engage after initial contact
            - Tone: Helpful, not pushy
            - Reference: Previous conversation
            - Add value: Share relevant insight or resource
            
            Respond in JSON:
            {{"subject": "<subject>", "body": "<email_body>"}}
            """,
            
            "proposal": f"""
            Write a proposal presentation email to {recipient}.
            
            Context:
            - Deal Value: ${context.get('deal_value', 'TBD')}
            - Tone: Professional, solution-focused
            - Include: Proposal summary, next steps, timeline
            
            Respond in JSON:
            {{"subject": "<subject>", "body": "<email_body>"}}
            """,
            
            "re_engagement": f"""
            Write a re-engagement email to {recipient} at {company}.
            
            Context:
            - Goal: Win back a stalled lead
            - Tone: Warm, acknowledging time passed
            - Include: What's new, special offer, CTA
            
            Respond in JSON:
            {{"subject": "<subject>", "body": "<email_body>"}}
            """
        }
        
        return prompts.get(template_type, prompts["cold_outreach"])
    
    # ====== SALES FORECASTING ======
    
    def forecast_revenue(self, days_ahead: int = 30) -> Dict[str, Any]:
        """
        Forecast revenue for the next N days
        Returns: {forecast_value, pipeline_health, growth_trend}
        """
        # Get all open deals
        open_deals = Deal.objects.filter(
            company=self.company,
            is_won=False,
            is_lost=False,
            deleted_at__isnull=True
        )
        
        total_forecast = sum(deal.calculate_forecast_value() or 0 for deal in open_deals)
        
        # Group by close date
        forecast_by_date = {}
        for deal in open_deals:
            if deal.expected_close_date:
                key = deal.expected_close_date.isoformat()
                forecast_by_date[key] = forecast_by_date.get(key, 0) + (deal.forecast_value or 0)
        
        # Calculate pipeline health
        stage_distribution = {}
        for deal in open_deals:
            stage = deal.stage.name if deal.stage else "Unknown"
            stage_distribution[stage] = stage_distribution.get(stage, 0) + 1
        
        return {
            "total_forecast_value": float(total_forecast),
            "forecast_by_date": forecast_by_date,
            "pipeline_health_score": self._calculate_pipeline_health(open_deals),
            "stage_distribution": stage_distribution,
            "open_deal_count": open_deals.count(),
            "average_deal_value": float(total_forecast / open_deals.count()) if open_deals.count() > 0 else 0
        }
    
    def _calculate_pipeline_health(self, deals) -> int:
        """Calculate pipeline health score 0-100"""
        if not deals:
            return 0
        
        score = 100
        
        # Penalize for stalled deals
        inactive_deals = sum(1 for d in deals if (datetime.now() - d.updated_at).days > 14)
        score -= min(inactive_deals * 5, 30)
        
        # Reward for high-probability deals
        high_prob_deals = sum(1 for d in deals if d.probability >= 70)
        score += min(high_prob_deals * 3, 20)
        
        # Penalize for deals at risk
        risky_deals = sum(1 for d in deals if d.risk_score and d.risk_score >= 70)
        score -= min(risky_deals * 4, 25)
        
        return max(0, min(100, score))
    
    # ====== ACTIVITY SUMMARIZATION ======
    
    def summarize_activity(self, activity: Activity) -> Dict[str, Any]:
        """
        Summarize an activity (call, meeting) and extract action items
        """
        if not activity.content:
            return {"summary": "", "action_items": [], "next_steps": ""}
        
        prompt = f"""
        Summarize this {activity.get_activity_type_display().lower()} activity and extract key information.
        
        Activity Content:
        {activity.content}
        
        Respond in JSON:
        {{
            "summary": "<2-3 sentence summary>",
            "action_items": ["<item1>", "<item2>"],
            "next_steps": "<recommended next action>",
            "sentiment": "<positive|neutral|negative>"
        }}
        """
        
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a business activity analyst."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.3,
                max_tokens=300
            )
            
            result = json.loads(response.choices[0].message.content)
            self._log_request("activity_summarization", prompt, result, {}, str(activity.id), response.usage.total_tokens)
            
            return result
        except Exception as e:
            logger.error(f"Activity summarization error: {e}")
            return {
                "summary": "",
                "action_items": [],
                "next_steps": "",
                "error": str(e)
            }


class AIAssistant:
    """AI Chat Assistant for CRM queries"""
    
    def __init__(self, company: Company, user_id: str):
        self.company = company
        self.user_id = user_id
        self.ai_service = AIService(company, user_id)
    
    def chat(self, message: str) -> str:
        """
        Process natural language CRM queries
        Examples:
        - "How many hot leads do I have?"
        - "Show me deals at risk"
        - "Summarize my activity this week"
        """
        
        # Parse intent from message
        intent = self._parse_intent(message)
        
        if intent == "leads_by_priority":
            return self._get_hot_leads()
        elif intent == "risky_deals":
            return self._get_risky_deals()
        elif intent == "task_summary":
            return self._get_task_summary()
        elif intent == "deal_analysis":
            return self._analyze_deals()
        else:
            return self._general_query(message)
    
    def _parse_intent(self, message: str) -> str:
        """Determine user intent from message"""
        message_lower = message.lower()
        
        if any(word in message_lower for word in ["hot lead", "best lead", "qualified"]):
            return "leads_by_priority"
        elif any(word in message_lower for word in ["risk", "at risk", "stalled"]):
            return "risky_deals"
        elif any(word in message_lower for word in ["task", "todo", "remind"]):
            return "task_summary"
        elif any(word in message_lower for word in ["deal", "forecast", "pipeline"]):
            return "deal_analysis"
        else:
            return "general"
    
    def _get_hot_leads(self) -> str:
        """Get hot leads summary"""
        hot_leads = Lead.objects.filter(
            company=self.company,
            priority="hot",
            deleted_at__isnull=True
        ).count()
        
        return f"You have {hot_leads} hot leads that need immediate attention."
    
    def _get_risky_deals(self) -> str:
        """Get risky deals"""
        risky = Deal.objects.filter(
            company=self.company,
            risk_level="high",
            is_won=False,
            is_lost=False
        ).count()
        
        return f"You have {risky} deals at high risk. Review them to prevent losses."
    
    def _get_task_summary(self) -> str:
        """Get upcoming tasks"""
        from apps.crm.models_extended import Task
        
        today = datetime.now().date()
        upcoming = Task.objects.filter(
            company=self.company,
            status='open',
            due_date__date__gte=today,
            due_date__date__lte=today + timedelta(days=7)
        ).count()
        
        return f"You have {upcoming} tasks due this week."
    
    def _analyze_deals(self) -> str:
        """Analyze deal pipeline"""
        forecast = self.ai_service.forecast_revenue()
        return f"Pipeline health: {forecast['pipeline_health_score']}%. Expected revenue: ${forecast['total_forecast_value']:,.0f}."
    
    def _general_query(self, message: str) -> str:
        """Handle general query with GPT"""
        # Add context from CRM
        context = self._build_crm_context()
        
        prompt = f"""
        You are a helpful CRM assistant. Answer the user's question based on their CRM data.
        
        User Question: {message}
        
        CRM Context:
        {context}
        
        Provide a helpful, concise response.
        """
        
        try:
            response = openai.ChatCompletion.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are a helpful CRM assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5,
                max_tokens=200
            )
            
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Chat error: {e}")
            return "I'm sorry, I couldn't process that. Please try again."
    
    def _build_crm_context(self) -> str:
        """Build context string for AI assistant"""
        from apps.crm.models_extended import Task
        
        leads_count = Lead.objects.filter(company=self.company, deleted_at__isnull=True).count()
        deals_count = Deal.objects.filter(company=self.company, is_won=False, is_lost=False).count()
        tasks_count = Task.objects.filter(company=self.company, status='open').count()
        
        return f"""
        - Total Leads: {leads_count}
        - Active Deals: {deals_count}
        - Open Tasks: {tasks_count}
        """
